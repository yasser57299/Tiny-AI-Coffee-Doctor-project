# Tiny AI Coffee Doctor

A CS4085 educational research prototype for five-label coffee leaf classification: Healthy, Miner, Rust, Cercospora, and Phoma. The branded v17.4 app runs locally with ONNX Runtime and uses **M2 Recovery v15**, the selective INT8 QDQ derivative of MobileNetV3-Small with CBAM. QDQ targets the two classifier linear layers. The packaged graph is 4.29 MiB.

![Historical v17 upload view](Tiny-AI-Coffee-Doctor/reports/Release_v1.1/screenshots/desktop_upload.png)

## Final research and software update
Use one sharp coffee leaf only. The software cannot confirm the plant species. Even a Healthy result can miss disease. Do not make treatment decisions from these scores. The new version adds guidance and bounded waiting. It preserves M2 and can still return busy responses or encounter timeouts.

[Three-seed results and transfer limitations](Tiny-AI-Coffee-Doctor/reports/Phase27/RESULTS.md) · [QA](Tiny-AI-Coffee-Doctor/reports/Phase27/FINAL_APPLICATION_QA.md) · [Release notes](Tiny-AI-Coffee-Doctor/reports/Phase27/FINAL_RELEASE_NOTES.md) · [Sources](Tiny-AI-Coffee-Doctor/reports/Phase27/REFERENCES.md)

[Latest aggregate development evidence](Tiny-AI-Coffee-Doctor/reports/Conference_IntelliSecAI_2027/README.md) · [Reproduce the published metrics and benchmarks](Tiny-AI-Coffee-Doctor/reports/Item4/REPRODUCIBILITY.md)

## Run the educational demo

Use 64-bit Python 3.12. From this repository on Windows PowerShell:

```powershell
cd Tiny-AI-Coffee-Doctor\app\portable_demo_v17
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-win-py312.lock.txt
.\.venv\Scripts\python.exe -B app.py --self-test
.\.venv\Scripts\python.exe -B app.py
```

Open http://127.0.0.1:8765/ and upload one coffee leaf photograph. The app directory contains the original approved artwork, web logo, favicon, ONNX files and pinned dependencies. Experimental four-level rust severity is disabled by default. Use `--port 0` and open the printed URL if the default port is unavailable. [Application guide](Tiny-AI-Coffee-Doctor/app/portable_demo_v17/README.md)

## Verified CPU memory benchmark

| Model | Baseline RSS (MiB) | Peak RSS (MiB) | Incremental RSS (MiB) | ONNX (MiB) | p50 (ms) | p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| M0 Recovery | 51.95 | 67.16 (66.77–67.75) | 15.15 | 5.82 | 1.862 | 2.426 |
| M1 Recovery | 51.93 | 67.57 (67.01–68.25) | 15.63 | 5.98 | 1.964 | 2.630 |
| M2 Recovery | 51.90 | 66.26 (66.04–66.86) | 14.40 | 4.29 | 1.918 | 2.463 |
| E4 | 51.90 | 67.48 (67.26–68.23) | 15.54 | 5.98 | 1.946 | 2.523 |

RSS summarizes eight isolated CPU processes per model. [Protocol and raw data](Tiny-AI-Coffee-Doctor/reports/Release_v1.1/MEMORY_BENCHMARK.md)

## Single-seed development results (1407)

| Model | BRACOL Macro-F1 (219) | PeruPhyto Macro-F1 (998) |
|---|---:|---:|
| M0 recovery | 80.64% | 69.77% |
| M1 full CBAM | 81.79% | 83.08% |
| M2 selective INT8 | 81.90% | 83.02% |
| E4 channel attention only | 78.06% | 70.73% |

M2 retained the matched M1 accuracy on both development sources and reduced its ONNX file size by 28.22%. In the v15 CPU session, M2 median latency was 1.973 ms and p95 was 2.510 ms, compared with 2.048 and 2.380 ms for M1. The v17 browser/API regression matched all 25 approved Phase 11 M2 predictions and scores. The four development scores in each column use matching images. BRACOL covers five classes. PeruPhyto evaluates Healthy and Rust and counts predictions in the other three labels as errors.

E4 measures the effect of removing the spatial gate while retaining channel attention. Full CBAM exceeded E4 on PeruPhyto by 12.36 Macro-F1 points, with a 95% paired interval of +10.04 to +14.83. The BRACOL interval crosses zero. These are development results from one matched training seed. Incomplete plant-lineage information, weak Cercospora recall in BRACOL and missed Rust cases in PeruPhyto limit generalization claims. Predictions are model scores for education and research. Independent field performance remains unverified.

[Results and charts](Tiny-AI-Coffee-Doctor/reports/Release_v1.1/RESULTS.md) · [Reproducibility](Tiny-AI-Coffee-Doctor/reports/Release_v1.1/REPRODUCIBILITY.md) · [Model and logo provenance](Tiny-AI-Coffee-Doctor/reports/Release_v1.1/PROVENANCE.md) · [Item 2](Tiny-AI-Coffee-Doctor/reports/Item2/README.md)

[Technical audit and CPU replay](Tiny-AI-Coffee-Doctor/reports/Release_v1.1/TECHNICAL_AUDIT_v1.3.md)

[Phase 18 application QA](Tiny-AI-Coffee-Doctor/reports/Release_v1.1/QA_ACCEPTANCE_v1.5.md)

[Three-seed research evidence, parameter counts and final application check](Tiny-AI-Coffee-Doctor/reports/Release_v1.1/PHASE20_FINAL_VERIFICATION.md)

## Current team

- Yasser Alassad
- Umar Ayyash
- Moataz Alahmadi

## Approved 502-image reserve

[Results, protocol, and aggregate reproduction](Tiny-AI-Coffee-Doctor/reports/Final_Reserved_Test/README.md). The frozen M2 reached 98.79% mean Macro-F1 (sample SD 0.16 percentage points) across three matched seeds. This is separate from BRACOL and PeruPhyto development and does not establish independent field performance.
