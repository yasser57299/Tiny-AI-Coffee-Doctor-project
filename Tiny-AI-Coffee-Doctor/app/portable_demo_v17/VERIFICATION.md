# Phase 9 verification

## Application baseline and scope

The starting point was the Drive Recovery v11 portable demo source, SHA-256 `f0c35040c9e2619baf653192646774742d0de6c2ac7ae8bd6fb49206fcd34eb5`. v16 retains the local CPU ONNX model-loading and hash-checking approach. It uses a new browser interface implemented with local HTML, CSS and JavaScript. The home page links to a research overview sourced from the verified v15 evaluation and the Item 2 evidence.

The application sends leaf pixels directly to the five-class model. The only network assets are the disease classifier and the optional severity classifier. The main API returns a label, its score, five ordered class scores, and severity availability. Startup, self-tests and inference use local model files. The absence of a verifiable exact approved Coffee Doctor logo led to a temporary typographic header.

## Disease runtime

The disease model's ONNX SHA-256 equals the verified v15 artifact. The runtime checks the signature, tensor types and class order. The pipeline applies EXIF orientation and RGB conversion, then an aspect-preserving bilinear fit and centered padding to 224 × 224 with RGB fill (124, 116, 104). It applies pixel scaling by 255, ImageNet mean and standard deviation, and contiguous FP32 NCHW layout [1, 3, 224, 224]. It uses all five logits to compute softmax. No center crop or score threshold is applied to the disease model.

## Runtime and browser checks

| Check | Observed result |
|---|---|
| CLI self-test | Passed with the disease model and with experimental severity enabled |
| Prediction parity against v15 | 30/30 top labels match. All 150 scores match exactly at saved precision |
| Sample scope | 15 BRACOL and 15 PeruPhyto images, allowlisted by sealed development path and SHA-256. Six predictions for each class |
| Image errors | Corrupt PNG, GIF, empty image, and undersized image return helpful HTTP 400 messages |
| Large input | 22.5 megapixels accepted, 25 megapixels refused. The HTTP handler rejects a declared size above 16 MiB |
| Experimental severity | Default and non-Rust requests are refused. After enabling the experiment, the browser sends one severity request only on explicit activation following a Rust prediction |
| Browser | Chrome desktop 1440 × 1040 and mobile emulation 390 × 844. Upload, drag and drop, preview, analysis, score bars, choosing another image, reset, error recovery and research navigation passed |
| Research UI | No page overflow on tested widths. Wide tables scroll within their containers |
| Data access | Verification used synthetic inputs and sealed v15 development samples |

The browser error recovery test intentionally injected an HTTP 500 response and verified a successful retry against the real endpoint. The tested artifacts and screenshot captures are archived with the Phase 9 release evidence.

## Severity provenance

The packaged historical ONNX matches the Recovery v11 SHA-256 and its configuration. The source checkpoint identity is recorded in the model manifest. The severity preprocessing uses EXIF-aware RGB, bilinear short-edge resize to 256, center crop at 224, pixel scaling and ImageNet normalization. Batch-one inference maps output indices 0–3 to `rust_level_1` through `rust_level_4`.

The historical checkpoint report `results/rust_severity_rocole/rust_severity_results.json` recorded validation accuracy of 70.0% and Macro-F1 of 59.64% on 90 RoCoLe images. It used a split with incomplete plant lineage. The later exploratory prefix-grouped study of frozen ImageNet features plus a logistic classifier recorded 62.75% accuracy and 44.76% Macro-F1 on 451 images. That study evaluates a separate recipe. The app conveys categorical estimates and provides no quantitative severity measurement.


## v17 presentation regression

The text above records the foundational v16 verification. See [v17 release notes](RELEASE_NOTES_v17.md) for the current presentation checks and exact regression results.
