"""Tiny AI Coffee Doctor educational application. Run locally with Python 3.11+."""
import argparse
import hashlib
import io
import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps, UnidentifiedImageError

BASE = Path(__file__).resolve().parent
CFG = json.loads((BASE / "pipeline_config.json").read_text(encoding="utf-8"))
CLASSES = ("Healthy", "Miner", "Rust", "Cercospora", "Phoma")
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
UPLOAD_LIMIT = 16 * 1024 * 1024
PIXEL_LIMIT = 40_000_000
SLOTS = threading.BoundedSemaphore(2)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def preprocess(image):
    rgb = ImageOps.exif_transpose(image).convert("RGB")
    padded = ImageOps.pad(rgb, (224, 224), Image.Resampling.BILINEAR, color=(124, 116, 104))
    pixels = np.asarray(padded, dtype=np.float32) / 255.0
    return np.ascontiguousarray(((pixels - MEAN) / STD).transpose(2, 0, 1)[None])


def softmax(z):
    z = np.asarray(z, dtype=np.float64)
    e = np.exp(z - z.max())
    return e / e.sum()


class Net:
    def __init__(self, severity_enabled=False):
        self.severity_enabled = severity_enabled
        spec = CFG["disease"]
        path = BASE / spec["onnx"]
        if sha256(path) != spec["sha256"]:
            raise ValueError("The disease model failed its SHA-256 check. Restore the packaged model.")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = opts.inter_op_num_threads = 1
        opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        for kind in ("intra", "inter"):
            opts.add_session_config_entry(f"session.{kind}_op.allow_spinning", "0")
        self.session = ort.InferenceSession(str(path), opts, providers=["CPUExecutionProvider"])
        inp, = self.session.get_inputs()
        out, = self.session.get_outputs()
        metadata = self.session.get_modelmeta().custom_metadata_map
        if (inp.name, inp.shape, out.name, out.shape) != ("image", [1, 3, 224, 224], "logits", [1, 5]):
            raise ValueError("The model has an incompatible input or output.")
        if inp.type != "tensor(float)" or out.type != "tensor(float)" or tuple(json.loads(metadata["class_order"])) != CLASSES or tuple(spec["classes"]) != CLASSES:
            raise ValueError("The model class order or tensor type is incompatible.")

    def predict(self, image):
        logits = self.session.run(["logits"], {"image": preprocess(image)})[0][0]
        if not np.isfinite(logits).all():
            raise RuntimeError("The model returned an invalid score.")
        scores = softmax(logits)
        index = int(np.argmax(scores))
        return {"label": CLASSES[index], "score": float(scores[index]), "scores": dict(zip(CLASSES, map(float, scores))),
                "severity_available": CLASSES[index] == "Rust" and self.severity_enabled}


def decode(raw):
    try:
        with Image.open(io.BytesIO(raw), formats=["JPEG", "PNG", "WEBP"]) as image:
            if image.width * image.height > PIXEL_LIMIT:
                raise ValueError("Choose an image of 40 megapixels or fewer.")
            if min(image.size) < 32:
                raise ValueError("Choose an image at least 32 pixels wide and high.")
            if round(224 * min(image.size) / max(image.size)) == 0:
                raise ValueError("Choose a less elongated crop of the coffee leaf.")
            if getattr(image, "n_frames", 1) != 1:
                raise ValueError("Choose a single still image.")
            image.load()
            return image.copy()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValueError("Could not read this image. Choose an intact JPEG, PNG or WebP file.") from exc


# Hold at most six waiting requests without buffering their images.
WAITERS = threading.BoundedSemaphore(6)

def acquire_slot():
    if SLOTS.acquire(blocking=False):
        return True
    if not WAITERS.acquire(blocking=False):
        return False
    try:
        return SLOTS.acquire(timeout=1.5)
    finally:
        WAITERS.release()


class Handler(BaseHTTPRequestHandler):
    timeout = 8
    def reply(self, status, body, content_type="application/json"):
        if content_type == "application/json":
            body = json.dumps(body, allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        name = path.lstrip("/") or "index.html"
        f = BASE / "static" / name
        types = {".html":"text/html; charset=utf-8", ".css":"text/css", ".js":"text/javascript", ".png":"image/png",
                 ".jpg":"image/jpeg",".webp":"image/webp",".svg":"image/svg+xml",".woff2":"font/woff2"}
        if not f.resolve().is_relative_to(BASE / "static") or f.suffix not in types or not f.is_file():
            return self.reply(404, {"error":"Page not found."})
        self.reply(200, f.read_bytes(), types[f.suffix])

    def reply_busy(self, length):
        # Read the bounded body before closing so Windows clients receive the 503.
        remaining = length
        try:
            while remaining:
                chunk = self.rfile.read(min(remaining, 64 * 1024))
                if not chunk:
                    return self.reply(400, {"error": "The upload did not finish."})
                remaining -= len(chunk)
        except TimeoutError:
            return self.reply(408, {"error": "The upload timed out. Try again."})
        except ConnectionError:
            return
        return self.reply(503, {"error": "The application is busy. Try again shortly."})

    def do_POST(self):
        if self.path not in ("/api/predict", "/api/severity"):
            return self.reply(404, {"error":"Unknown request."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length > UPLOAD_LIMIT:
            return self.reply(413, {"error":"Choose a file of 16 MiB or less."})
        if length <= 0:
            return self.reply(400, {"error":"Choose a coffee leaf image first."})
        self.connection.settimeout(8)
        if not acquire_slot():
            return self.reply_busy(length)
        image = None
        try:
            try:
                raw = self.rfile.read(length)
                if len(raw) != length:
                    return self.reply(400, {"error": "The upload did not finish."})
                image = decode(raw)
            except TimeoutError:
                return self.reply(408, {"error": "The upload timed out. Try again."})
            except ConnectionError:
                return
            except ValueError as exc:
                return self.reply(400, {"error":str(exc)})
            del raw
            result = self.server.network.predict(image)
            if self.path == "/api/severity":
                if not result["severity_available"]:
                    return self.reply(409, {"error":"Experimental severity is available only for an eligible Rust result."})
                import severity
                result = severity.predict(image)
            self.reply(200, result)
        except (ConnectionError, TimeoutError):
            return
        except Exception:
            logging.exception("Analysis failed")
            self.reply(500, {"error":"Analysis could not finish. Check the local model files and try again."})
        finally:
            SLOTS.release()
            if image is not None:
                image.close()


class LocalServer(ThreadingHTTPServer):
    request_queue_size = 32


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--enable-experimental-severity", action="store_true",
                        help="Offer experimental severity after a Rust result.")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    network = Net(args.enable_experimental_severity or CFG.get("severity_enabled", False))
    if args.self_test:
        result = network.predict(Image.new("RGB", (320,160), "green"))
        if tuple(result["scores"]) != CLASSES or not np.isclose(sum(result["scores"].values()), 1):
            raise RuntimeError("Self-test failed.")
        print("PASS: disease model SHA-256, class order, signatures and synthetic inference.")
        if network.severity_enabled:
            import severity
            outcome = severity.predict(Image.new("RGB", (320, 160), "green"))
            if outcome["label"] not in severity.CLASSES or not 0 <= outcome["score"] <= 1:
                raise RuntimeError("Severity self-test failed.")
            print("PASS: experimental severity model SHA-256, signature and synthetic inference.")
        return
    with LocalServer(("127.0.0.1", args.port), Handler) as server:
        server.network = network
        print(f"Tiny AI Coffee Doctor: http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
