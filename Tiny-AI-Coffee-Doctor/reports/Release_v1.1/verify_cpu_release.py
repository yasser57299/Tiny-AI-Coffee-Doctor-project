"""Verify frozen Coffee Doctor ONNX inference and saved aggregates without datasets."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import runpy

import numpy as np
import onnxruntime as ort
from PIL import Image


PROJECT = "Tiny-AI-Coffee-Doctor"
APP = f"{PROJECT}/app/portable_demo_v17"
REPORT = f"{PROJECT}/reports/Release_v1.1"
LABELS = ("Healthy", "Miner", "Rust", "Cercospora", "Phoma")
PATHS = {
    "M0_recovery": f"{REPORT}/models/M0_recovery_v15.onnx",
    "M1_recovery": f"{REPORT}/models/M1_recovery_v15.onnx",
    "M2_recovery": f"{APP}/models/M2_recovery_v15.onnx",
    "E4_recovery": f"{REPORT}/models/E4_recovery_v17.onnx",
    "severity": f"{APP}/models/severity.onnx",
}
COHORTS = {"bracol_heldout": ("BRACOL", 219), "peruphyto_heldout": ("PeruPhyto", 998)}
METRIC_KEYS = ("accuracy", "macro_f1", "balanced_accuracy")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def session(path):
    options = ort.SessionOptions()
    options.intra_op_num_threads = options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    for thread_kind in ("intra", "inter"):
        options.add_session_config_entry(f"session.{thread_kind}_op.allow_spinning", "0")
    result = ort.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])
    require(result.get_providers() == ["CPUExecutionProvider"], "Unexpected execution provider.")
    return result


def verify_preprocessing(app):
    preprocess = app["preprocess"]
    image = Image.new("RGB", (96, 48), (64, 128, 192))
    tensor = preprocess(image)
    require(tensor.dtype == np.float32 and tensor.shape == (1, 3, 224, 224) and tensor.flags.c_contiguous,
            "Preprocessing tensor format changed.")
    expected_rgb = np.empty((224, 224, 3), dtype=np.float32)
    expected_rgb[:, :] = (124, 116, 104)
    expected_rgb[56:168, :] = (64, 128, 192)
    expected = ((expected_rgb / 255 - np.array([.485, .456, .406], dtype=np.float32))
                / np.array([.229, .224, .225], dtype=np.float32)).transpose(2, 0, 1)[None]
    np.testing.assert_array_equal(tensor, expected)
    exif = Image.new("RGB", (64, 32))
    exif.paste((64, 128, 192), (0, 0, 32, 32))
    rotated = exif.transpose(Image.Transpose.ROTATE_270)
    exif.getexif()[274] = 6
    np.testing.assert_array_equal(preprocess(exif), preprocess(rotated))
    np.testing.assert_array_equal(preprocess(Image.new("L", (64, 64), 42)),
                                  preprocess(Image.new("RGB", (64, 64), (42, 42, 42))))
    return tensor


def verify_models(root):
    evidence = root / REPORT / "evidence"
    selected = load(evidence / "selected_models.json")
    protocol = load(evidence / "v15_evaluation_configuration.json")
    app_dir = root / APP
    app = runpy.run_path(str(app_dir / "app.py"))
    tensor = verify_preprocessing(app)
    config = load(app_dir / "pipeline_config.json")
    severity = load(app_dir / "severity_config.json")
    manifest = load(app_dir / "model_manifest.json")
    require(config["severity_enabled"] is False and tuple(config["disease"]["classes"]) == LABELS,
            "Application defaults or class mapping changed.")
    require(tuple(manifest["models"][0]["classes"]) == LABELS and
            manifest["models"][1]["classes"] == severity["classes"], "Packaged class records disagree.")
    require(config["disease"]["onnx"] == manifest["models"][0]["file"] and
            severity["onnx"] == manifest["models"][1]["file"], "Configured graph paths disagree.")
    require(manifest["models"][0]["sha256"] == config["disease"]["sha256"] ==
            selected[PATHS["M2_recovery"]]["sha256"] and
            manifest["models"][1]["sha256"] == severity["sha256"] == selected[PATHS["severity"]]["sha256"],
            "Packaged graph digests disagree.")
    lineage = load(evidence / "v15_quantization_configuration.json")
    require(lineage["parent_onnx_sha256"] == selected[PATHS["M1_recovery"]]["sha256"]
            == manifest["models"][0]["parent_onnx_sha256"], "INT8 parent lineage disagrees.")
    facts = {}
    for model, rel in PATHS.items():
        path = root / rel
        model_hash = sha(path)
        require({"sha256": model_hash, "bytes": path.stat().st_size} == selected[rel],
                f"Frozen model digest mismatch: {model}")
        runtime = session(path)
        graph_input, = runtime.get_inputs()
        graph_output, = runtime.get_outputs()
        sev = model == "severity"
        size = 4 if sev else 5
        batch = "batch" if sev else 1
        require((graph_input.name, graph_input.type, graph_input.shape)
                == ("input" if sev else "image", "tensor(float)", [batch, 3, 224, 224])
                and (graph_output.name, graph_output.type, graph_output.shape)
                == ("logits", "tensor(float)", [batch, size]), f"Invalid tensor contract: {model}")
        metadata = runtime.get_modelmeta().custom_metadata_map
        if not sev:
            require(tuple(json.loads(metadata["class_order"])) == LABELS
                    and metadata["preprocessing"] == protocol["preprocessing"]
                    and metadata["partition_freeze_sha256"] == protocol["freeze_sha256"],
                    f"Graph semantics changed: {model}")
        out, = runtime.run(["logits"], {graph_input.name: tensor})
        require(out.shape == (1, size) and np.isfinite(out).all(), f"Synthetic inference failed: {model}")
        facts[model] = {"sha256": model_hash, "bytes": path.stat().st_size,
                        "synthetic_logits_sha256": hashlib.sha256(out.tobytes()).hexdigest()}
    return facts


def score_matrix(cm, supported):
    cm = np.asarray(cm, dtype=np.int64)
    require(cm.shape == (5, 5) and (cm >= 0).all() and cm.sum() > 0, "Invalid confusion matrix.")
    support = cm.sum(axis=1)
    predicted = cm.sum(axis=0)
    correct = np.diag(cm)
    require(tuple(np.flatnonzero(support > 0)) == tuple(supported), "Ground-truth label coverage changed.")
    return {
        "accuracy": float(correct.sum() / cm.sum()),
        "macro_f1": float(np.mean(2 * correct[supported] / (support + predicted)[supported])),
        "balanced_accuracy": float(np.mean(correct[supported] / support[supported])),
        "support": int(cm.sum()),
    }


def verify_metrics(root):
    folder = root / REPORT / "evidence"
    archived = {
        "v15": load(folder / "v15_metrics.json"),
        "v17": load(folder / "e4_metrics.json"),
    }
    table = rows(folder / "model_comparison.csv")
    paired = rows(folder / "paired_differences.csv")
    efficiency = rows(folder / "efficiency.csv")
    html = (root / APP / "static/research.html").read_text(encoding="utf-8")
    chart = dict(re.findall(r'data-cohort="([^"]+)".*?<ul class="chart">(.*?)</ul>', html, re.S))
    result = {}
    for role, (cohort, n) in COHORTS.items():
        supported = [0, 1, 2, 3, 4] if cohort == "BRACOL" else [0, 2]
        result[cohort] = {}
        for model in ("M0_recovery", "M1_recovery", "M2_recovery", "E4_recovery"):
            phase = "v17" if model == "E4_recovery" else "v15"
            source = archived[phase]["recovery"][role][model]
            computed = score_matrix(source["confusion_matrix"], supported)
            require(source["support"] == computed["support"] == n, f"Unexpected published support: {cohort}")
            tab, = [r for r in table if r["cohort"] == cohort and r["model"] == model
                    and r["protocol"].startswith(phase)]
            for name in METRIC_KEYS:
                require(abs(computed[name] - source[name]) < 1e-12
                        and abs(computed[name] * 100 - float(tab[name + "_pct"])) < 1e-7,
                        f"Published metric disagrees: {cohort}, {model}, {name}")
            short = model.split("_")[0]
            displayed = re.search(fr'data-model="{short}".*?--bar-size:([0-9.]+)%.*?<strong>([0-9.]+)%', chart[cohort])
            expected = f"{100 * computed['macro_f1']:.2f}"
            require(displayed and displayed[2] == expected and float(displayed[1]) == float(expected),
                    f"App chart disagrees: {cohort}, {model}")
            result[cohort][model] = computed
        for record in (r for r in paired if r["cohort"] == cohort):
            key = record["candidate"] + "_vs_" + record["reference"]
            stats = archived[record["phase"]]["paired_comparisons"][role][key]
            metric = stats["paired_delta_percentage_points"][record["metric"]]
            expected = (metric["point"], *metric["ci95"], stats["n"])
            actual = tuple(float(record[x]) for x in ("delta_pp", "ci95_low_pp", "ci95_high_pp", "n"))
            np.testing.assert_allclose(actual, expected, atol=1e-10, rtol=0)
    require(len(paired) == 36 and len(efficiency) == 6, "Incomplete release evidence.")
    for row in efficiency:
        report = archived[row["phase"]]
        timing = report["cpu_onnx_latency"][row["model"]]
        size = report["model_artifacts"][row["model"]]["bytes"]
        require(size == int(row["onnx_bytes"]) and timing["n"] == int(row["measurements"]), "Size/timing count mismatch.")
        for key in ("median_ms", "p95_ms"):
            require(abs(timing[key] - float(row[key])) < 1e-10, "Published timing disagrees.")
    return result


def verify(root):
    return {"status": "PASS", "onnxruntime": ort.__version__, "model_checks": verify_models(root),
            "metrics_recomputed_from_confusion_matrices": verify_metrics(root)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    print(json.dumps(verify(args.root.resolve()), indent=2))
