# Supervisor-approved 502-image reserved classification evaluation

The original JMuBEN/JMuBEN2 seed-42 reserve contained 558 image records. The approved rule removed exactly 56 records with an archived canonical perceptual hash within Hamming distance two of historical training/validation metadata. The recomputed index set matched the private audit and the same 56 were recovered against the effective historical training and validation records. Exclusions removed 48 Miner and 8 Rust examples. Selection ended before inference. No model, score threshold or deployment decision changed after evaluation. The BRACOL and PeruPhyto results remain separate development evidence.

| Model | Accuracy (%) | Macro-F1 (%) |
|---|---:|---:|
| M0 | 97.94 +/- 0.81 | 98.14 +/- 0.99 |
| M1 | 98.47 +/- 0.12 | 98.79 +/- 0.16 |
| M2 | 98.47 +/- 0.12 | 98.79 +/- 0.16 |
| E4 | 98.47 +/- 0.30 | 98.83 +/- 0.29 |
| M0 INT8 | 97.94 +/- 0.81 | 98.14 +/- 0.99 |
| MobileNetV2 | 97.21 +/- 1.21 | 97.62 +/- 0.65 |
| Majority | 38.84 | 11.19 |

The table reports means and sample standard deviations across seeds 1407, 1408 and 1409, except for the deterministic training-only Miner majority. All models output five classes. This cohort has five supported reference classes.

For the original 558, the pHash sensitivity totals were 56, 91 and 164 at distances 2, 4 and 8. After the authorized exclusion, 35 and 108 remain within distances 4 and 8 respectively. These are perceptual-screen candidates. Original-photo, plant and acquisition lineage is unresolved. The 502-image cohort supports a bounded reserve result. It cannot establish independent field performance. Healthy has 11 records.

M2 and the matched full-attention FP32 graph have identical aggregate accuracy and macro-F1 for all three seeds. The same is true for M0 INT8 and M0. Aggregate equality gives no per-image parity guarantee. Adding the spatial gate changes mean macro-F1 by -0.04 percentage points relative to channel-only attention. Miner to Phoma was M2's most frequent error for all three seeds (7, 6, 6). MobileNetV2 reached lower macro-F1 here than M0 despite attaining the highest development mean on each earlier cohort. Results do not justify changing the deployed model.

Efficiency values are from the earlier seed-1407 controlled CPU replay on synthetic tensors. M2 occupies 4.502 decimal MB versus 6.272 MB for its FP32 parent, a 28.22% reduction. Their archived warm CPU medians are 2.147 and 2.125 ms respectively. The replay did not demonstrate a speedup. No benchmarks or retraining were conducted for the reserve.

Run `python verify_results.py` with Python 3.10+ for aggregate verification using only the released CSVs. For authorized research access, sealed manifest and image byte hashes, matching hashes for all frozen graphs, toolchain versions and the attempt marker must be verified before any sanctioned run. The one-time scoring event for this release is complete. The public tables contain no per-image predictions, identifiers, model weights or restricted images. See [frozen preprocessing and runtime](../Conference_IntelliSecAI_2027/FROZEN_EVALUATION_PROTOCOL.md) and [development evidence](../Conference_IntelliSecAI_2027/README.md). This release resolves the previously suspended reserve designation for the one specific 502-image cohort.

- Approved manifest SHA-256 `cbc1a703802c2c51fd2f869ab59186026ef260a2e87a7fac1a18cf38bda180ac`
- [Per-seed scores](PER_SEED_RESULTS.csv), [class metrics](PER_CLASS_METRICS.csv), [confusion counts](CONFUSION_COUNTS.csv), [paired changes](PAIRED_CONTRASTS.csv) and [top errors](TOP_ERRORS.csv).
