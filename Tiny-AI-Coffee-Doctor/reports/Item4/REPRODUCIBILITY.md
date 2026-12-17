# Reproduce the university development evidence

## Verify the public tables

From the repository root, run:

```console
python Tiny-AI-Coffee-Doctor/reports/Item4/verify_development.py
```

Use Python 3.10 or later. The verifier uses the standard library and reads the released aggregate counts and raw CPU timings only. Its expected summary is 38 development matrices and 16,000 CPU calls from 80 isolated workers. Run normally, without Python optimization, so archive integrity assertions stay active.

The [conference evidence supplement](../Conference_IntelliSecAI_2027/README.md) contains per-seed, per-class and aggregate results. [Item 3](../Item3/README.md) contains the historical benchmark and original matched model comparison. The later controlled CPU replay covers six graph families. Do not pool the historical and replay sessions or mix a particular seed with a mean over seeds.

## Definitions and environment

- Models output five labels in the order Healthy, Miner, Rust, Cercospora, Phoma. BRACOL has 219 development records in five supported classes. PeruPhyto has 998 development records, 499 Healthy and 499 Rust. The distinct 219-record BRACOL validation role was used for selection.
- Accuracy uses every reference. Macro-F1 averages only labels with positive reference support. Unsupported predictions remain errors and stay visible in the full confusion matrix. Precision is undefined when a label is never predicted; absent-class recall and F1 are stored blank. Report sample SD across matched seeds 1407, 1408 and 1409; the training-only majority is deterministic.
- For approved local image replay, verify filenames and hashes using [FROZEN_MODEL_HASHES.csv](../Conference_IntelliSecAI_2027/FROZEN_MODEL_HASHES.csv). Use EXIF-corrected RGB, centered aspect-preserving bilinear fit to 224 × 224, pad RGB (124, 116, 104), scale to [0, 1] and apply ImageNet normalization. Use contiguous FP32 NCHW batch 1, CPUExecutionProvider and first-index argmax. The training-only majority class is Miner.
- For approved local CPU replay, use the seed-1407 graphs, Windows 11, Python 3.12.14, NumPy 2.2.6, ONNX Runtime 1.22.1 and the [benchmark worker](../Conference_IntelliSecAI_2027/benchmark_memory.py). Preserve one pinned logical CPU, one intra-op thread, one inter-op thread, a shared 1 × 3 × 224 × 224 tensor, 50 warm-ups and 200 timed calls in eight independent workers. Warm latency covers session inference. The RSS aggregate is the median of the worker process peaks. Quartiles are linearly interpolated over all timed calls. Graph MB is decimal and RSS MiB is binary. The operation proxy uses twice the logical convolution and linear MACs.
- See the [frozen procedure](../Conference_IntelliSecAI_2027/FROZEN_EVALUATION_PROTOCOL.md) and the [reserve metadata audit](RESERVE_METADATA_AUDIT.md) for the separate reserved role. No reserved scoring is authorized or required for any reproduction command above. Dataset access, exact private manifests, and weights are separate from the public aggregate reproduction.
