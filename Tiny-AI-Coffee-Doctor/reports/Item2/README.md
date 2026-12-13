# Tiny AI Coffee Doctor · Item 2

## Original evidence

- [Milestone 1: Related work and datasets](https://github.com/yasser57299/Tiny-AI-Coffee-Doctor-project/blob/c75e09cdf05f462fc6fcc70646c7744439cb5e45/Tiny-AI-Coffee-Doctor/reports/Item2/Milestone1_Related_Work_and_Dataset.pdf), [literature comparison](https://github.com/yasser57299/Tiny-AI-Coffee-Doctor-project/blob/c75e09cdf05f462fc6fcc70646c7744439cb5e45/Tiny-AI-Coffee-Doctor/reports/Item2/Literature_Comparison_Table.pdf) and [architecture diagram](https://github.com/yasser57299/Tiny-AI-Coffee-Doctor-project/blob/c75e09cdf05f462fc6fcc70646c7744439cb5e45/Tiny-AI-Coffee-Doctor/reports/Item2/Architecture_Diagram.png).
- [Milestone 2: Technical approach](https://github.com/yasser57299/Tiny-AI-Coffee-Doctor-project/blob/c75e09cdf05f462fc6fcc70646c7744439cb5e45/Tiny-AI-Coffee-Doctor/reports/Item2/Milestone2_Technical_Approach.pdf), [fixed-batch diagnostic source listing](Item2_Baseline_Check.ipynb), [train/validation-only verifier](code/verify_splits.py) and [historical split summary](evidence/split_summary.json).
- The original fixed-batch sanity check passed on 15 training images, seed 42. Historical internal validation results stay in their original split and evaluation context.

## Final addendum

The matched v15 development comparisons complete E1–E3. E4 v17 completed the Milestone 2 comparison between full CBAM and a version with the spatial gate removed. The original milestone PDF still records the plan as of its publication. See the [updated Item 2 addendum](FINAL_RESULTS_ADDENDUM.md), [final results](../Release_v1.1/RESULTS.md) and [course requirement audit](../Release_v1.1/COURSE_REQUIREMENTS.md).

The [Phase 15 CPU benchmark](../Release_v1.1/MEMORY_BENCHMARK.md) fills the matched inference-memory evidence gap.

The development split verifier requires the dedicated private train/validation CSV via `--train-validation-csv`. Row-level split artifacts are archived privately. The historical split summary preserves recorded counts.
