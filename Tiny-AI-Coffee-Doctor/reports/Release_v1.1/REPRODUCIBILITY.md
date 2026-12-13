# Research reproducibility

- [App launch](../../app/portable_demo_v17/README.md) uses Python 3.12, NumPy, Pillow and ONNX Runtime from the app's pinned requirements. The app directory is sufficient for CPU inference.
- Archived notebooks cover v13 diagnostics, v14 baseline recovery, v15 full CBAM and selective INT8, and v17 E4. The release notebook copies use `COFFEE_DOCTOR_WORKSPACE` or the current directory as the workspace root. The original notebooks and research settings are preserved in the private handover. Data archives, raw locked inputs, training caches and local environments are outside this repository. Review results with the archived aggregate files independently of notebook execution.
- The frozen recovery protocol SHA-256 is `97a206deb9d983df5dd8634da390c47e393aaaf3ed73592b22c626659a84ac79`. Data roles comprise 2,934 training, 219 checkpoint selection, 219 BRACOL development and 998 PeruPhyto development images. Original row-level manifests and checkpoints are retained in the private research handover.
- Recovery runs used PyTorch 2.7.1+cu128 and torchvision 0.22.1+cu128 on RTX 3060 Ti. Batch size 16, ImageNet initialization, AdamW, cosine LR and a ten-epoch budget were matched with seed 1407. That release run used seed 1407. The supplementary matched runs used 1408 and 1409. See the [three-seed evidence](PHASE20_FINAL_VERIFICATION.md).
- v15 and v17 benchmark timings use an Intel Core i7-12700F, ONNX Runtime 1.22.1 CPUExecutionProvider, batch one, one intra-op and inter-op thread, six balanced rounds and 20 warm-ups per model per round. Each model's 288 recorded calls cover the same 48 tensors per round. Timings are inference-only. Compare within session. [Environment and policy](evidence/v15_evaluation_configuration.json)
- [Model provenance and integrity](PROVENANCE.md) identifies the selected deployment and research comparators. Keep historical validation, matched external development and application smoke tests distinct.

## Repeat the Phase 15 CPU benchmark

From the repository root, use Windows, Python 3.12 and the app's pinned dependencies.
Run the benchmark with a new output directory. It uses only the four approved ONNX artifacts and a generated tensor.

```powershell
python -B Tiny-AI-Coffee-Doctor/reports/Release_v1.1/benchmark_memory.py --root . --out ./memory-run-new
```

See the [memory protocol and limitations](MEMORY_BENCHMARK.md). The original notebook experiments still require the private, approved workspace inputs and runtimes.

## Dataset-free v18 CPU replay

Start from the repository root using the app's Python environment.

```powershell
& './Tiny-AI-Coffee-Doctor/app/portable_demo_v17/.venv/Scripts/python.exe' -B Tiny-AI-Coffee-Doctor/reports/Release_v1.1/verify_cpu_release.py --root .
```

See the [v18 CPU replay notebook](notebooks/CoffeeDoctor_CPU_REPLAY_v18_EN.ipynb) and
the [Phase 16 technical audit](TECHNICAL_AUDIT_v1.3.md) for scope and reproducibility prerequisites.
