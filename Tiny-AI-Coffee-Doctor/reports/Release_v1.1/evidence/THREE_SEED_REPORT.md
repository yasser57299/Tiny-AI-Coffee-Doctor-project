# Three matched recovery seeds

Seeds 1407, 1408 and 1409 completed the same frozen-role comparison for M0, M1, M2 and E4. Seed 1407 comes from the verified v1.5 evidence. The additional GPU experiments replayed the same approved training, checkpoint selection and development roles. M2 was derived separately from each matched M1 with the same training-only calibration manifest and selective two-layer QDQ. App v17.3 still deploys the original verified seed-1407 M2.

| Model | BRACOL dev Macro-F1, mean ± SD | PeruPhyto dev Macro-F1, mean ± SD |
|---|---:|---:|
| M0 | 81.42% ± 0.80 pp | 69.40% ± 10.99 pp |
| M1 | 81.07% ± 0.92 pp | 71.11% ± 19.40 pp |
| M2 | 80.81% ± 1.46 pp | 71.25% ± 19.11 pp |
| E4 | 81.00% ± 2.56 pp | 68.89% ± 11.48 pp |

SD is the sample standard deviation across the three training seeds, in percentage points. The two cohorts remain development evidence. Each cohort, class mapping, checkpoint selection rule and eligibility mask stayed fixed. Nothing from the reserved test partition was used. The headline release comparisons and paired bootstrap figures in v1.5 remain the original seed-1407 artifacts.
