# Tiny AI Coffee Doctor — Item 2 evidence workspace

CS4085 | Milestones 1 and 2 | AI-assisted review materials, not a finished team-authored report.

## Files
- `Milestone1_Related_Work_and_Dataset.pdf`: report outline, source/license checks, real dataset statistics and splits.
- `Milestone2_Technical_Approach.pdf`: model diagram, block profile, historical baseline evidence and experimental plan.
- `Literature_Comparison_Table.pdf`: seven source-based paper summaries for team verification.
- `Architecture_Diagram.png`: shape-checked M0 diagram.
- `evidence/`: original saved results and manifests, derived counts/profile and loss plots.
- `code/verify_splits.py`: reproduce manifest-level checks without generating a new split.
- `Item2_Baseline_Check.ipynb`: Colab fixed-training-batch diagnostic; completed (PASS).

## Reproduction
1. Download JMuBEN v1 (https://doi.org/10.17632/t2r6rszp5c.1) and JMuBEN2 v1 (https://doi.org/10.17632/tgv3zb82nd.1), both CC BY 4.0. Retain attribution and archive paths; RoCoLe v2 (https://doi.org/10.17632/c5yvn32dzg.2) is a separate extension.
2. `pip install pandas`, then `python code/verify_splits.py` from this folder. This checks saved IDs and class counts, not original-photo independence.
3. Use the original data-preparation and training notebooks (not included here; obtain from the team) to reproduce the historical run. Do not replace original preprocessing or rerun reserved tests.
4. Run the new Colab diagnostic using the existing Drive archive and training manifest. The completed result is archived in `evidence/overfit_one_batch/`. No rerun is required.

## Fixed-batch diagnostic (completed)
PASS: 15 training images (3 per class), seed 42, Tesla T4, 4 steps, accuracy 13.33% to 100%, cross-entropy 1.75989 to 0.02065. All sample hashes match the training manifest. This checks implementation trainability, not external accuracy. Historical weights and reserved test were not used.

## Research status
Historical M0 validation: accuracy 97.73%, macro-F1 98.08%; M1 and M2 historical comparison is validation-only. Original-photo and plant independence are unresolved. Do not tune using the frozen test.

## Before submitting
Read and verify seven papers; complete the report in your own words, cite AI use, verify the 25% limit, confirm actual contributions and instructor access. Obtain original M0/data-preparation notebooks; the one-batch check is complete. Use the course AI mentor to check understanding and respond to its questions. A separate Blackboard slot was not confirmed; ask the instructor about submission method and share PDF/GitHub as required.
