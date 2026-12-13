# Final submission verification

## Three matched research seeds

The development comparison includes seeds 1407, 1408 and 1409. Selective M2 QDQ derives separately from each paired M1; the portable app still uses the verified seed-1407 M2. The application Research page, original paired intervals, and v1.5 release figures describe the original frozen seed-1407 experiment.

- [Three-seed Macro-F1 table and interpretation](evidence/THREE_SEED_REPORT.md)
- [Accuracy, Macro-F1 and balanced accuracy mean and sample SD](evidence/three_seed_summary.csv)
- [Metrics for each seed and cohort](evidence/three_seed_development_results.csv)
- [Exact parameter counts](evidence/exact_parameter_counts.csv)
- [Frozen training settings](evidence/Matched-Recovery-Protocol.json)
- [Model sizes, CPU latency and peak RSS](MEMORY_BENCHMARK.md)

M2 retains the M1 learned coefficient count. Static INT8 QDQ targets the two classifier linear layers. E4 retains channel attention and removes the 98-parameter spatial gate. The original single-seed E4 result and bootstrap intervals are reported separately in [Results](RESULTS.md). PeruPhyto shows substantial across-seed variability. Neither development fold establishes independent field performance.

## Application smoke test

Chrome submitted 50 approved BRACOL development images through v17.3, with 10 per class selected by a fixed SHA-256 ranking before inference. M2 classified 43/50 correctly (86%). Specific counts were Healthy 10/10, Miner 9/10, Rust 10/10, Cercospora 4/10, Phoma 10/10. All 50 predictions and all five scores exactly matched separately executed ONNX inference. Seven classification errors occurred and there were no processing failures. Three Cercospora errors had scores at or above 90%. The checks covered approved branding, upload, results, reset, both Research charts, educational warnings and experimental Rust Severity. The severity workflow is disabled by default and has no field validity claim.

An eight-fresh-connection loopback trial returned 32/32 successful page requests. Concurrent uploads yielded four predictions and twelve expected HTTP 503 busy responses. No transport timeout recurred in this bounded trial. The previous intermittent timeout remains a known limitation. The software smoke test reuses the development population, has a balanced class mix, and does not provide an independent accuracy estimate.
