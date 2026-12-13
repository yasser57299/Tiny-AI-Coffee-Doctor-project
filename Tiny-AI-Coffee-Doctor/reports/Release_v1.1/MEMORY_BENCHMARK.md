# Phase 15 CPU inference memory benchmark

Windows 11, 12th Gen Intel(R) Core(TM) i7-12700F, Python 3.12.14, NumPy 2.2.6 and ONNX Runtime 1.22.1 CPUExecutionProvider. All workers were pinned to logical CPU 0 and ran one at a time. Each model was measured in eight fresh processes, with order balanced across eight rounds. Each process loaded one frozen ONNX file, warmed up with 50 calls and timed 200 calls. Each model used the same generated batch-one contiguous FP32 NCHW tensor, with shape 1 × 3 × 224 × 224 and ImageNet normalization. PCG64 seed 1501 controls the synthetic input.

The runtime used one intra-op and one inter-op thread, sequential execution, full graph optimization, default-enabled CPU arena, memory pattern and reuse, and disabled thread spinning. The driver verified all four model hashes and the workers verified input/output signatures, class order and repeated synthetic logits.

## Results

| Model | Baseline RSS (MiB) | Peak RSS (MiB) | Incremental RSS (MiB) | ONNX (MiB) | p50 (ms) | p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| M0 Recovery | 51.95 | 67.16 (66.77–67.75) | 15.15 | 5.82 | 1.862 | 2.426 |
| M1 Recovery | 51.93 | 67.57 (67.01–68.25) | 15.63 | 5.98 | 1.964 | 2.630 |
| M2 Recovery | 51.90 | 66.26 (66.04–66.86) | 14.40 | 4.29 | 1.918 | 2.463 |
| E4 | 51.90 | 67.48 (67.26–68.23) | 15.54 | 5.98 | 1.946 | 2.523 |

Memory values are medians across eight process observations. Peak RSS parentheses give the observed min–max. Latency p50/p95 pool 1,600 timed calls per model, with per-worker percentiles preserved in the raw process table. File sizes are exact byte counts in the summary CSV.

M2 used 1.31 MiB less median peak RSS and 1.23 MiB less median incremental RSS than M1 in this session. Its p50 and p95 were both lower in Phase 15. The earlier v15 session recorded a lower p50 and a higher p95 for M2 than M1. Latency depends on the workload and runtime conditions.

## Measurement boundaries

- Baseline RSS is the Windows process working set immediately before session creation, after Python, NumPy, ONNX Runtime, the synthetic tensor and timer storage have been initialized.
- Peak RSS is the process-lifetime `PeakWorkingSetSize` read from Windows `GetProcessMemoryInfo` immediately after the timed calls. Each worker verifies that the pre-session lifetime peak is lower than its loading peak, so pre-session activity does not determine the reported maximum.
- Incremental RSS is peak minus baseline within each process, then summarized across processes. The reported medians can differ from subtracting the two group medians. Working set includes resident private and shareable pages.
- Latency surrounds only the warm `InferenceSession.run` call and Python call overhead. Loading, upload, image decoding, preprocessing and the browser are outside the timing. The RSS measurement covers the isolated inference process, including model load and warm-up. Browser and whole-application memory, training memory and GPU memory are outside scope.
- These are measurements for one workstation, software stack and synthetic input. Repeatability describes process launches under this protocol. Eight process trials are independent from the number of model training seeds. Percentiles describe the observed calls and do not establish a universal speed ranking.

[Configuration](evidence/memory_benchmark_configuration.json) · [Summary](evidence/memory_benchmark_summary.csv) · [Process observations](evidence/memory_benchmark_runs.csv) · [Individual samples](evidence/memory_benchmark_latency_calls.csv) · [Benchmark script](benchmark_memory.py)
