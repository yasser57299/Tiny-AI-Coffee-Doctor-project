# Tiny AI Coffee Doctor v17.4

Use one sharp, well-lit coffee leaf only. No automatic species check is performed. Healthy does not exclude disease. Any prior verification notes describe the historical release. This update adds stronger guidance and a six-place, 1.5-second admission wait while keeping two active inference slots.

This branded local educational research prototype classifies photographs of coffee leaves into Healthy, Miner, Rust, Cercospora and Phoma. Upload a single coffee leaf photograph. The result shows prediction scores and a short description. Even high scores can accompany errors. Images are processed in the local application.

## Install and start

Use Python 3.11 or 3.12. Extract the package and open a terminal in the `portable_demo_v17` directory. The package includes both ONNX files. It uses NumPy, Pillow and ONNX Runtime on CPU. Python runtime dependencies install through pip.

On Windows PowerShell, with 64-bit CPython 3.12 and its Python launcher:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-win-py312.lock.txt
.\.venv\Scripts\python.exe -B app.py --self-test
.\.venv\Scripts\python.exe -B app.py
```

If the launcher is unavailable, use the full path to your installed CPython 3.12 interpreter in the environment creation command. A working pip package index is needed at installation. The Windows lock includes the verified transitive dependencies.

On macOS or Linux, install compatible CPU wheels from the cross-platform direct requirements. Those platforms were not exercised during this audit:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B app.py --self-test
.venv/bin/python -B app.py
```

Open http://127.0.0.1:8765. Ctrl+C stops the server. Add `--port 8766` to select a different local port, or `--port 0` and open the assigned URL printed in the terminal. The shipped bundle was exercised on Windows 11 with Python 3.12 and Chrome. A Python wheel compatible with the target platform is required for ONNX Runtime.

## Use

- Upload JPEG, PNG or WebP using the picker or drag and drop. Use a still image of at least 32 pixels in each dimension, at most 40 megapixels, and at most 16 MiB.
- Select **Analyze leaf**, then read the top label and five scores. Select **Reset** to clear the photo and its scores.
- Open **Research** for model comparisons, benchmark conditions and limitations.
- To make experimental rust grading available for a session, add `--enable-experimental-severity` to the launch command. After a Rust prediction, select **Estimate rust severity**. Levels 1–4 are historical categorical research labels. The optional model has limited validation for agricultural use. Add the same flag to `--self-test` to exercise its hash, contract and synthetic inference.

## Model and limits

M2 Recovery v15 uses five-way softmax scores and fixed FP32 batch-one model input/output. Only the two classifier linear layers are selectively quantized. M2 missed 170 of 499 rust cases in the PeruPhyto development cohort and eight of 13 Cercospora cases in the BRACOL development cohort. Development performance is specific to the cohort and protocol. Use this application for education and research demonstrations.

The application starts with its packaged model and relative configuration files. It runs without the original project, datasets, archives, Torch, hardware acceleration or cloud services. See [Model manifest](model_manifest.json) and [Verification report](VERIFICATION.md).

## Brand assets

The user-approved source file is preserved at branding/approved-logo-original.png. The header uses a lossless WebP derivative and the browser icon a resized PNG of the same artwork. The v17.1 patch corrects the displayed URL for an automatically assigned port and updates the manifest release label. It preserves both ONNX files, configurations, preprocessing and prediction behavior.

v17.2 puts the coffee-leaf input scope next to the displayed result and accepts photos through a bounded 40-megapixel admission limit. The existing 16 MiB encoded-file limit, 32-pixel minimum dimension, two-request inference bound, models and scientific preprocessing remain in place. Busy requests receive an explicit retry response after the bounded upload is consumed.

v17.3 increases the local connection backlog for simultaneous arrivals. The two-request inference bound still applies.
