# Item 2 final addendum

This addendum updates the experimental status of the original Item 2 milestone evidence. Keep the milestone documents for the original plan and evidence provenance.

## Milestone 1 and evaluation scope

The recovery protocol uses 2,934 JMuBEN/BRACOL training images and a separate 219-image BRACOL checkpoint-selection fold. Final matched development comparisons use 219 distinct BRACOL images and 998 PeruPhyto images. PeruPhyto remained outside training and checkpoint selection. Preserve source annotations, test protections and plant-lineage limitations when describing the data.

## Milestone 2 sections 6–8

| ID | Matched comparison | Verified outcome |
|---|---|---|
| E1 | Full CBAM M1 versus M0 | PeruPhyto Macro-F1 +13.31 points. BRACOL +1.15 points with paired interval crossing zero. |
| E2 | Selective INT8 M2 versus FP32 M1 | 28.22% smaller file, unchanged accuracy in both development cohorts, lower median and higher p95 in the v15 CPU session. |
| E3 | M2 versus M0 | M2 improves PeruPhyto Macro-F1 from 69.77% to 83.02%. BRACOL 80.64% versus 81.90%, with paired interval crossing zero. |
| E4 | Full CBAM M1 versus channel-only E4 | Completed. Full CBAM gained 12.36 Macro-F1 points on PeruPhyto (95% paired interval +10.04 to +14.83). BRACOL estimate +3.73, with interval crossing zero. |

Recovery and E4 used one matched seed (1407). Phase 15 measured 32 isolated ONNX Runtime CPU processes. Across-seed variation, browser memory and GPU memory remain unmeasured. [Phase 15 CPU memory and timing](../Release_v1.1/MEMORY_BENCHMARK.md) Historical internal validation, recovery development comparisons and v17 UI smoke tests should each retain their own scope. The five-class app is an educational prototype. [Verified values and supporting evidence](../Release_v1.1/RESULTS.md)
