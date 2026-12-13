# Coffee Doctor technical audit v1.3

## Application

The v17 release was installed in a fresh Windows x64 CPython 3.12 virtual environment with the documented pip command, NumPy, Pillow and the CPU ONNX Runtime package. The default port, self-tests, local pages and assets, JPEG/PNG/WebP requests, invalid uploads and the disabled severity endpoint were exercised. Synthetic inputs verify software behavior.

The v17.1 maintenance patch reports the actual listening port when `--port 0` is requested, corrects the packaged manifest release label, and supplies the verified Windows dependency lock. The disease and severity graphs, preprocessing, class order, model configuration and browser prediction flow retain their v17 behavior. The packaged application still runs on loopback and uses CPUExecutionProvider explicitly.

## Reproducibility without training

| Check | Evidence |
|---|---|
| CPU model and saved result verification | The [CPU verifier](verify_cpu_release.py) checks all five ONNX digests and tensor signatures, disease class order and normalization, the M1 parent reference, synthetic inference, saved confusion matrices, result tables and application charts. |
| Frozen development replay | In the authorized private workspace, all four disease models reproduced **4,868** top-label, logit and score records across the 219 BRACOL and 998 PeruPhyto development images. Both saved paired stratified bootstrap analyses matched. [Aggregate replay verification](evidence/DEVELOPMENT_REPLAY.json) |
| PyTorch checkpoint parity | The original v13/v14/v15/v17 notebook cells ran on CPU with their execution switches disabled. Existing M0, M1 and E4 checkpoints matched their ONNX top labels on three generated preprocessing probes each. The original v14 evaluation tensors matched application preprocessing exactly on those probes. [Notebook and checkpoint verification](evidence/ARCHIVED_NOTEBOOK_CHECKPOINT_REPLAY.json) |
| M2 lineage | The two selected Gemm layers reproduced 594,944 signed INT8 weight values from the verified M1 FP32 parent. The ONNX checker passed on all five packaged graphs. |
| Research figures | Three previously published figure sources were regenerated from the archived numeric tables. The parsed PDF content streams and comparison PNG pixels matched. [Graph and figure verification](evidence/FIGURES_AND_GRAPH_VERIFICATION.json) |

The public checkout includes [the runnable CPU replay notebook](notebooks/CoffeeDoctor_CPU_REPLAY_v18_EN.ipynb) and its command-line equivalent. It checks synthetic inference and recalculates saved aggregate development metrics. The original checkpoint parity and full development replay also require private, hash-verified checkpoints, role manifests, approved development image sources and the archived research helper modules. The four older experiment notebooks document those workflows. Keep their execution switches disabled for the archived review. Historical training and quantization were audited through the exported graphs, configurations and saved artifacts. This audit did not run training or regenerate the calibration pipeline.

## Repository preparation

The staged update covers the authorized Coffee Doctor repository. It contains the selected compact ONNX graphs, approved branding, code and verified evidence. Historical coursework references are kept as source evidence. The maintenance overlay proposes excluding five existing row-level split artifacts from the public tree. The historical repository script and split summary establish that the combined provisional manifest includes a reserved partition. The audit used the safe aggregate records and source code to verify this finding.

The final GitHub plan records the proposed removals separately. The current remote tree and its commit history still retain the baseline files until an authorized repository action is taken. A future ordinary change to the current tree does not remove historical blobs. The private historical archives retain their previous versions.

Windows x64 and CPython 3.12 are the verified installation target. Other platforms depend on compatible wheels and remain untested here. The numerical results remain development evidence from a single matched training seed.
