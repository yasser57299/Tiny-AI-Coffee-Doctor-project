# Verified Coffee Doctor research results

Historical M0, M1 and selective M2 reached 98.08%, 95.82% and 95.82% Macro-F1 on the original 529-image internal validation cohort. The frozen original models transferred poorly. On the later matched development subsets, historical Macro-F1 was 15.24–17.68% in BRACOL and 0.60–0.80% in PeruPhyto. Historical preprocessing, class mapping and model parity were independently verified. The v12 BRACOL archive had publisher-alias concerns, and the final figures use the later eligible subsets.

## Matched recovery

| Model | BRACOL accuracy | BRACOL Macro-F1 | PeruPhyto accuracy | PeruPhyto Macro-F1 |
|---|---:|---:|---:|---:|
| M0 recovery | 90.41% | 80.64% | 60.92% | 69.77% |
| M1 recovery, full CBAM | 89.50% | 81.79% | 77.96% | 83.08% |
| M2 recovery, selective INT8 | 89.50% | 81.90% | 77.96% | 83.02% |
| E4, channel-only | 89.04% | 78.06% | 64.53% | 70.73% |

BRACOL (219) includes five classes. PeruPhyto (998) averages Healthy and Rust and counts predictions outside those classes as errors. Both cohorts were frozen before recovery comparisons. PeruPhyto stayed outside training and model selection. [Comparison data](evidence/model_comparison.csv) · [Matched generalization figure](figures/01_matched_external_macro_f1.pdf)

## E4 and uncertainty

The E4 candidate retained M1's channel attention and removed the 98-parameter spatial gate. It used the same initialization, manifests, selection rule, training budget and seed 1407. Its checkpoint was selected at epoch 10. Full CBAM outperformed E4 by 12.36 Macro-F1 points in PeruPhyto (95% paired interval +10.04 to +14.83). The BRACOL difference was +3.73 points (−0.77 to +8.91). Intervals are conditional on the evaluated images and single trained instances. The experiment measures adding spatial attention to channel attention. Spatial-only attention remains unmeasured. The [three-seed evidence](PHASE20_FINAL_VERIFICATION.md) reports supplementary variation across training seeds; it does not extend these paired bootstrap intervals. [Paired effects](evidence/paired_differences.csv) · [E4 aggregate metrics](evidence/e4_metrics.json) · [E4 verification](evidence/e4_verification.json) · [Figure](figures/02_paired_cbam_e4_int8.pdf)

## CPU inference memory and timing

| Model | Baseline RSS (MiB) | Peak RSS (MiB) | Incremental RSS (MiB) | ONNX (MiB) | p50 (ms) | p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| M0 Recovery | 51.95 | 67.16 (66.77–67.75) | 15.15 | 5.82 | 1.862 | 2.426 |
| M1 Recovery | 51.93 | 67.57 (67.01–68.25) | 15.63 | 5.98 | 1.964 | 2.630 |
| M2 Recovery | 51.90 | 66.26 (66.04–66.86) | 14.40 | 4.29 | 1.918 | 2.463 |
| E4 | 51.90 | 67.48 (67.26–68.23) | 15.54 | 5.98 | 1.946 | 2.523 |

M2 used 1.31 MiB less median peak RSS and 1.23 MiB less median incremental RSS than M1 in this session. Its p50 and p95 were both lower in Phase 15. The earlier v15 session recorded a lower p50 and a higher p95 for M2 than M1. Latency depends on the workload and runtime conditions. [Phase 15 methodology and raw data](MEMORY_BENCHMARK.md)

## Deployment

M2 uses two selectively quantized linear layers and preserves the five-class output order. It retains M1 accuracy on both matched cohorts, with 99.54% BRACOL and 99.20% PeruPhyto top-label agreement. The file decreased from 5.98 to 4.29 MiB. In the v15 CPU session, M2 median/p95 timing was 1.973/2.510 ms against M1's 2.048/2.380 ms. [Size and timing](evidence/efficiency.csv) · [Figure](figures/03_v15_model_efficiency.pdf)

v17 applies the approved branding to the verified v16 inference payload. All 25 development-photo browser/API scores matched the saved Phase 11 run. M2 recognized 329 of 499 PeruPhyto Rust cases and 5 of 13 BRACOL Cercospora cases. Educational scores can be high on errors, and independent field reliability remains unmeasured. [Application regression summary](evidence/v17_regression_summary.json)
