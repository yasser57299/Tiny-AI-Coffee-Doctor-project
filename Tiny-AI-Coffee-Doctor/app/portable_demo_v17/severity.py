"""Exploratory RoCoLe grading for an eligible Rust result requested by the user."""
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps


BASE = Path(__file__).resolve().parent
CLASSES = ("rust_level_1", "rust_level_2", "rust_level_3", "rust_level_4")
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


@lru_cache(maxsize=1)
def _session():
    config = json.loads((BASE / "severity_config.json").read_text(encoding="utf-8"))
    path = BASE / config["onnx"]
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != config["sha256"] or tuple(config["classes"]) != CLASSES:
        raise ValueError("The severity model or its class order failed verification.")
    options = ort.SessionOptions()
    options.intra_op_num_threads = options.inter_op_num_threads = 1
    session = ort.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])
    image, = session.get_inputs()
    logits, = session.get_outputs()
    if (image.name, image.type, image.shape) != ("input", "tensor(float)", ["batch", 3, 224, 224]):
        raise ValueError("Incompatible severity model input.")
    if (logits.name, logits.type, logits.shape) != ("logits", "tensor(float)", ["batch", 4]):
        raise ValueError("Incompatible severity model output.")
    return session


def _preprocess(image):
    rgb = ImageOps.exif_transpose(image).convert("RGB")
    w, h = rgb.size
    if min(w, h) < 32:
        raise ValueError("Choose an image at least 32 pixels wide and high.")
    width, height = (256, 256 * h // w) if w < h else (256 * w // h, 256)
    left, top = round((width - 224) / 2), round((height - 224) / 2)
    resized = rgb.resize((width, height), Image.Resampling.BILINEAR)
    crop = resized.crop((left, top, left + 224, top + 224))
    pixels = np.asarray(crop, dtype=np.float32) / 255.0
    return np.ascontiguousarray(((pixels - MEAN) / STD).transpose(2, 0, 1)[None])


def predict(image):
    """Return the winning RoCoLe label and its uncalibrated softmax score."""
    logits = _session().run(["logits"], {"input": _preprocess(image)})[0]
    if logits.shape != (1, 4) or not np.isfinite(logits).all():
        raise RuntimeError("Invalid severity logits.")
    values = logits[0].astype(np.float64)
    exponentials = np.exp(values - values.max())
    index = int(values.argmax())
    return {"label": CLASSES[index], "score": float(exponentials[index] / exponentials.sum())}
