# Final evidence | Phases 19–27
Application v17.4, unchanged M2 Recovery v15 seed 1407. Historical application checks used v17.3. Research release v1.5 remains frozen. Earlier version recommendations belong to their original dates.

## Matched experiments and transfer


Development Macro-F1 in percent, mean ± sample SD over seeds 1407, 1408 and 1409. BRACOL uses five reference classes and PeruPhyto two. Both retain five outputs.

| Model | BRACOL (219) | PeruPhyto (998) | Size MiB | CPU median ms | Peak RSS MiB |
|---|---:|---:|---:|---:|---:|
| M0 Small | 81.42 ± 0.80 | 69.40 ± 10.99 | 5.82 | 1.862 | 67.16 |
| M1 + CBAM | 81.07 ± 0.92 | 71.11 ± 19.40 | 5.98 | 1.964 | 67.57 |
| M2 selective INT8 | 80.81 ± 1.46 | 71.25 ± 19.11 | 4.29 | 1.918 | 66.26 |
| E4 channel only | 81.00 ± 2.56 | 68.89 ± 11.48 | 5.98 | 1.946 | 67.48 |

M2 reduces ONNX size by **28.22%** relative to M1. CPU figures use the original eight-process single-thread benchmark. The deployed instance scored 81.90% and 83.02% development Macro-F1. Keep these single-seed results separate from the table.

## Application and transfer

- **Phase 20** — 43/50 correct in a balanced development smoke check. Browser and standalone agreed on 50/50, with zero serial processing failures.
- **Phase 21** — 5/17 scored web photos correct. One of 18 inputs had an uncertain label. Rust 0/5.
- **Phase 22** — 5/43 original vs 9/43 augmented QDQ on a different web collection. Only three Phoma examples.
- **Phase 23** — 236 additional Colombian training records. Uganda had 120 source-labelled files across three categories. Three-seed accuracy rose **25.83% → 40.83%** and Macro-F1 **28.77% → 46.51%**. Rust recall rose 29.17% → 55.00%. Phoma recall fell 39.17% → 30.00%. BRACOL Macro-F1 fell 1.98 pp. The candidate missed the adoption gates.

**Caption caveat** — Web collections and Uganda are exploratory. Uganda lacks Miner and Cercospora and includes transformed files with incomplete parent lineage. No independently validated farm accuracy is available.


## Phase 24–27
Phase 24 consolidated earlier results. Phase 25 selection (175 images) compared two-view mean logits with expanded whole-only inference. Mean macro-F1 was 82.85% vs 80.77%. The separate 44-image calibration subset provided temperatures. Prior Uganda diagnostics reached 49.43% macro-F1 for combined. These are distinct collections.

Phase 26 compared identical 43 coffee photos with reference counts Healthy 20, Miner 1, Rust 20, Cercospora 1 and Phoma 1. 39 black-background RGB images dominate. Plant independence unconfirmed. Primary accuracy 22/43 (51.16%) to 23/43 (53.49%), macro-F1 29.78% to 19.29%. Rust 1/20 to 3/20. Three-seed mean accuracy 45.74% to 54.26%, macro-F1 27.79% to 19.31%. The candidate missed mandatory gates. Three non-leaf controls were unscored. No qualified independent test.

Phase 27 is software verification. Desktop parity 89/89, mobile replay 5/5. Four desktop file errors were expected. Neither input filter shipped. A 64-request direct repeat at eight workers improved successes from 18 to 64, with intermittent transport errors in the initial suite. No classifier training. All reviewed collections are diagnostic or development evidence.

## Reproduction scope
Use the existing Release_v1.1 reproducibility guide and Phase 20 evidence for the matched 1407, 1408 and 1409 classifier runs. M0 is MobileNetV3-Small, M1 adds CBAM, M2 is selectively quantized from M1 and E4 retains channel attention only. Aggregate per seed before computing sample SD. Score five outputs and macro-average supported reference classes. The archived experimental runs are summarized here. This patch does not provide external photos, training weights or a new training pipeline.

For local regression run the README self-test, then compare the same permitted photo on both versions with CPU ONNX Runtime. Apply EXIF orientation, RGB, bilinear fit with centered (124,116,104) padding to 224 square and ImageNet normalization. Check all five scores. The Phase 25 comparator averaged equal logits of the whole view and central 160 crop resized to 224. Temperatures used separate validation records. Neither experimental model nor a new rejection rule is in the release. See [decision](FINAL_MODEL_DECISION.md) and [QA](FINAL_APPLICATION_QA.md).
