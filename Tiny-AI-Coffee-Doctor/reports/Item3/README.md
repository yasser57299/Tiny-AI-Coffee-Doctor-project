# CS4085 Item 3 | Preliminary results evidence

The matched development comparison uses seeds 1407, 1408 and 1409 and the original M0, full-CBAM M1, selective INT8 M2 and channel-only E4. See [the results table](ITEM3_RESULTS.csv), [paired ablation](ITEM3_ABLATION.csv), [CPU benchmark](ITEM3_BENCHMARK.csv), [figures](FIGURE_INDEX.md) and [separate review notes](ITEM3_REVIEW.md).

Accuracy and macro-F1 are calculated within each development cohort and summarized by mean and sample SD. Macro-F1 uses five reference classes in BRACOL and two in PeruPhyto. Any prediction outside the supported reference classes counts as an error. No external diagnostic or locked-test observations enter these tables.

## Reproduce the evidence

Run `python summarize_benchmark.py .` to recompute the latency quartiles, median, tail latency and process memory from the archived eight-worker logs. Run `python make_figures.py .` with ReportLab installed to regenerate the PDF figures from aggregate CSVs. See `data/experimental_configuration.json`, `data/model_hashes.json` and `data/memory_benchmark_configuration.json` for the split and model identities. Match SHA-256 before using any locally authorized graph.

For a new Windows benchmark, use the original `benchmark_memory.py` with Python 3.12.14, NumPy 2.2.6 and ONNX Runtime 1.22.1. From the repository root run `python Tiny-AI-Coffee-Doctor/reports/Item3/benchmark_memory.py --root . --out item3-replay`. The archived implementation expects the four seed-1407 ONNX graphs and the selected model index at their existing release paths. Compare new results separately from the historical benchmark. The timing excludes image preprocessing and browser overhead.

MACs count convolution and linear arithmetic alone. The original model export scripts counted convolution output elements times kernel area times input channels per group, plus linear output elements times input features. Reported operation counts use 2 per MAC. INT8 QDQ changes numerical representation and serialized bytes while preserving logical parameter positions and MACs.

References: [BRACOL v1](https://data.mendeley.com/datasets/yy2k5y8mxg/1), [JMuBEN publication](https://pubmed.ncbi.nlm.nih.gov/34095388/), [PeruPhyto v2](https://data.mendeley.com/datasets/mfpxg4y65r/2), [MobileNetV3](https://arxiv.org/abs/1905.02244), [CBAM](https://www.ecva.net/papers/eccv_2018/papers_ECCV/html/Sanghyun_Woo_Convolutional_Block_Attention_ECCV_2018_paper.php) and [ONNX Runtime QDQ](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html).

The technical evidence is public. The course packet and student identifiers are retained in the private submission folder. AI assistance covered programmatic verification and visualization, assembly, and separate constructive review. Student-authored Results and final declarations are pending.

## Later verification

The [Item 4 evidence verifier](../Item4/REPRODUCIBILITY.md) checks the archived Item 3 CPU figures and the expanded development metrics from aggregate inputs. The [conference evidence supplement](../Conference_IntelliSecAI_2027/README.md) contains the subsequent baselines and controlled CPU replay and does not replace the Item 3 historical comparisons.


[Later approved reserve results](../Final_Reserved_Test/README.md) are reported separately and do not change the preliminary results in this milestone.
