"""Measure isolated Windows CPU process memory and warm ONNX inference latency."""

import argparse
import csv
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

import numpy as np
import onnxruntime as ort


PROJECT = "Tiny-AI-Coffee-Doctor"
REPORT = f"{PROJECT}/reports/Release_v1.1"
INDEX = f"{REPORT}/evidence/selected_models.json"
MODELS = {
    "M0 Recovery": f"{REPORT}/models/M0_recovery_v15.onnx",
    "M1 Recovery": f"{REPORT}/models/M1_recovery_v15.onnx",
    "M2 Recovery": f"{PROJECT}/app/portable_demo_v17/models/M2_recovery_v15.onnx",
    "E4": f"{REPORT}/models/E4_recovery_v17.onnx",
}
CLASSES = ["Healthy", "Miner", "Rust", "Cercospora", "Phoma"]
ORDERS = ((0, 1, 3, 2), (1, 2, 0, 3), (2, 3, 1, 0), (3, 0, 2, 1)) * 2
WARMUPS = 50
CALLS = 200
MIB = 1024**2


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


class ProcessMemory(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        *[(name, ctypes.c_size_t) for name in (
            "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
            "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage",
            "PagefileUsage", "PeakPagefileUsage",
        )],
    ]


def windows_metrics():
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    handle = kernel.GetCurrentProcess()
    affinity = kernel.GetProcessAffinityMask
    mask = ctypes.c_size_t()
    system_mask = ctypes.c_size_t()
    affinity.argtypes = [wintypes.HANDLE, ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(ctypes.c_size_t)]
    affinity.restype = wintypes.BOOL
    set_affinity = kernel.SetProcessAffinityMask
    set_affinity.argtypes = [wintypes.HANDLE, ctypes.c_size_t]
    set_affinity.restype = wintypes.BOOL
    if not affinity(handle, ctypes.byref(mask), ctypes.byref(system_mask)):
        raise ctypes.WinError(ctypes.get_last_error())
    first_cpu = mask.value & -mask.value
    if not first_cpu or not set_affinity(handle, first_cpu):
        raise ctypes.WinError(ctypes.get_last_error())

    memory_info = psapi.GetProcessMemoryInfo
    memory_info.argtypes = [
        wintypes.HANDLE, ctypes.POINTER(ProcessMemory), wintypes.DWORD,
    ]
    memory_info.restype = wintypes.BOOL
    stats = ProcessMemory()
    stats.cb = ctypes.sizeof(stats)

    def read_memory():
        if not memory_info(handle, ctypes.byref(stats), stats.cb):
            raise ctypes.WinError(ctypes.get_last_error())
        return stats.WorkingSetSize, stats.PeakWorkingSetSize

    return first_cpu.bit_length() - 1, read_memory


def worker(model):
    cpu, read_memory = windows_metrics()
    pixels = np.random.Generator(np.random.PCG64(1501)).integers(
        0, 256, size=(1, 3, 224, 224), dtype=np.uint8
    )
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 3, 1, 1)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(1, 3, 1, 1)
    tensor = np.ascontiguousarray((pixels.astype(np.float32) / 255.0 - mean) / std)
    input_sha256 = hashlib.sha256(tensor.tobytes()).hexdigest()
    del pixels, mean, std
    feeds = {"image": tensor}
    durations_ns = np.empty(CALLS, dtype=np.int64)
    durations_ns.fill(0)
    options = ort.SessionOptions()
    options.intra_op_num_threads = options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    options.enable_cpu_mem_arena = options.enable_mem_pattern = options.enable_mem_reuse = True
    for kind in ("intra", "inter"):
        options.add_session_config_entry(f"session.{kind}_op.allow_spinning", "0")

    baseline, baseline_peak = read_memory()
    session = ort.InferenceSession(str(model), options, providers=["CPUExecutionProvider"])
    after_load, load_peak = read_memory()
    inp, = session.get_inputs()
    out, = session.get_outputs()
    require(session.get_providers() == ["CPUExecutionProvider"], "Unexpected ORT provider.")
    require((inp.name, inp.shape, inp.type) == ("image", [1, 3, 224, 224], "tensor(float)"),
            "Unexpected input signature.")
    require((out.name, out.shape, out.type) == ("logits", [1, 5], "tensor(float)"),
            "Unexpected output signature.")
    require(json.loads(session.get_modelmeta().custom_metadata_map["class_order"]) == CLASSES,
            "Unexpected class order.")

    for _ in range(WARMUPS):
        output, = session.run(["logits"], feeds)
    after_warmup, warmup_peak = read_memory()
    for i in range(CALLS):
        start = time.perf_counter_ns()
        output, = session.run(["logits"], feeds)
        durations_ns[i] = time.perf_counter_ns() - start
    final, peak = read_memory()
    require(0 < baseline <= baseline_peak < load_peak <= warmup_peak <= peak and final <= peak
            and after_load <= load_peak and after_warmup <= warmup_peak,
            "Memory counter ordering failed or the baseline high-water mark dominated the run.")
    require(np.isfinite(output).all() and (durations_ns > 0).all(), "Invalid logits or timing.")
    return {
        "pid": os.getpid(), "logical_cpu": cpu, "input_sha256": input_sha256,
        "logits_sha256": hashlib.sha256(output.tobytes()).hexdigest(),
        "baseline_rss_bytes": baseline, "baseline_peak_rss_bytes": baseline_peak,
        "after_load_rss_bytes": after_load, "after_load_peak_rss_bytes": load_peak,
        "after_warmup_rss_bytes": after_warmup, "after_warmup_peak_rss_bytes": warmup_peak,
        "final_rss_bytes": final, "peak_rss_bytes": peak, "incremental_rss_bytes": peak - baseline,
        "durations_ns": durations_ns.tolist(),
    }


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def measure(root, output):
    index = json.loads((root / INDEX).read_text(encoding="utf-8"))
    for key in MODELS.values():
        path = root / key
        require(path.stat().st_size == index[key]["bytes"] and digest(path) == index[key]["sha256"],
                f"Model integrity failure: {key}")

    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    names = tuple(MODELS)
    runs, calls = [], []
    for round_id, order in enumerate(ORDERS, 1):
        for position, model_index in enumerate(order, 1):
            name = names[model_index]
            flags = ["-S"] if sys.flags.no_site else []
            worker_args = [sys.executable, *flags, "-B", str(Path(__file__).resolve()),
                           "--worker", str(root / MODELS[name])]
            proc = subprocess.run(worker_args, env=env, check=True, capture_output=True, text=True)
            row = json.loads(proc.stdout)
            points = row.pop("durations_ns")
            require(len(points) == CALLS, "Incomplete latency sample.")
            run_id = {"round": round_id, "position": position, "model": name}
            row["median_ms"] = float(np.median(points) / 1e6)
            row["p95_ms"] = float(np.percentile(points, 95) / 1e6)
            runs.append({**run_id, **row})
            calls.extend({**run_id, "call": i, "duration_ns": p} for i, p in enumerate(points, 1))

    require(len({r["input_sha256"] for r in runs}) == len({r["logical_cpu"] for r in runs}) == 1,
            "Workers did not share the same tensor and logical CPU.")
    require(len(runs) == len(set(r["pid"] for r in runs)) == len(ORDERS) * len(MODELS),
            "Workers were not observed as distinct processes.")
    summary = []
    for name, model_key in MODELS.items():
        group = [r for r in runs if r["model"] == name]
        values = [p["duration_ns"] / 1e6 for p in calls if p["model"] == name]
        require(len(group) == len(ORDERS) and len({r["logits_sha256"] for r in group}) == 1,
                f"Inconsistent repeated inference for {name}.")
        row = {"model": name, "model_bytes": index[model_key]["bytes"],
               "model_sha256": index[model_key]["sha256"], "replicates": len(group),
               "timed_calls": len(values)}
        for field in ("baseline_rss", "peak_rss", "incremental_rss"):
            metric = [r[f"{field}_bytes"] / MIB for r in group]
            row.update({f"{field}_median_mib": float(np.median(metric)),
                        f"{field}_min_mib": min(metric), f"{field}_max_mib": max(metric)})
        row.update({"pooled_latency_p50_ms": float(np.median(values)),
                    "pooled_latency_p95_ms": float(np.percentile(values, 95)),
                    "run_latency_p50_min_ms": min(r["median_ms"] for r in group),
                    "run_latency_p50_max_ms": max(r["median_ms"] for r in group)})
        summary.append(row)

    import winreg
    processor_key = r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, processor_key) as key:
        cpu_model = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    config = {
        "platform": platform.platform(), "cpu_model": cpu_model, "python": platform.python_version(),
        "numpy": np.__version__, "onnxruntime": ort.__version__, "provider": "CPUExecutionProvider",
        "logical_cpu": runs[0]["logical_cpu"], "threads": {"intra_op": 1, "inter_op": 1},
        "execution_mode": "ORT_SEQUENTIAL", "graph_optimization": "ORT_ENABLE_ALL",
        "arena": True, "memory_pattern": True, "memory_reuse": True, "thread_spinning": False,
        "input_shape": [1, 3, 224, 224], "input_dtype": "float32", "synthetic_pcg64_seed": 1501,
        "input_sha256": runs[0]["input_sha256"], "classes": CLASSES,
        "warmups_per_worker": WARMUPS, "timed_calls_per_worker": CALLS,
        "rounds": [[names[i] for i in order] for order in ORDERS],
    }
    output.mkdir(parents=True, exist_ok=False)
    (output / "memory_benchmark_configuration.json").write_text(
        json.dumps(config, indent=2) + "\n", encoding="utf-8"
    )
    write_csv(output / "memory_benchmark_summary.csv", summary)
    write_csv(output / "memory_benchmark_runs.csv", runs)
    write_csv(output / "memory_benchmark_latency_calls.csv", calls)
    print(json.dumps({"status": "PASS", "workers": len(runs), "timed_calls": len(calls),
                      "numpy": np.__version__, "onnxruntime": ort.__version__, "summary": summary}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Repository or overlay root")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    require(os.name == "nt", "This benchmark requires Windows working-set counters.")
    if args.worker:
        print(json.dumps(worker(args.worker)))
    elif args.out:
        measure(args.root.resolve(), args.out.resolve())
    else:
        parser.error("--out is required for a new benchmark")


if __name__ == "__main__":
    main()
