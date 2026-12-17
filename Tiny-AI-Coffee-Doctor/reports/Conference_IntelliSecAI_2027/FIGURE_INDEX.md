# Research figures

Final reserved-test figures are pending an approved exact split. These panels use development evidence only.

- [Vector PDF](Figures/01_individual_seed_results.pdf). Dots are individual training seeds. Diamonds and whiskers show mean and sample SD. The majority rule is deterministic. The macro denominators are five and two reference classes respectively. Source PER_SEED_RESULTS.csv; DEVELOPMENT_SUMMARY.csv.
- [Vector PDF](Figures/02_attention_ablation_and_qdq.pdf). Each line connects a matched training seed. Channel attention isolates removal of the spatial gate. INT8 comparisons use their own matching FP32 parent. Source PER_SEED_RESULTS.csv.
- [Vector PDF](Figures/03_quality_and_efficiency.pdf). Accuracy and macro-F1 summarize three seeds. Runtime and graph size use controlled seed-1407 inference replay. Error bars show the predictive sample SD. Source DEVELOPMENT_SUMMARY.csv; EFFICIENCY_BENCHMARK.csv.
- [Vector PDF](Figures/04_class_recall.pdf). Each cell averages available matched seed recalls. Gray cells lack reference support. The majority rule has one deterministic result. Source PER_CLASS_METRICS.csv.
- [Vector PDF](Figures/05_confusion_bracol.pdf). Counts for seed 1407 and the deterministic majority rule. Blank reference classes in PeruPhyto have zero support. Source CONFUSION_COUNTS.csv.
- [Vector PDF](Figures/05_confusion_peruphyto.pdf). Counts for seed 1407 and the deterministic majority rule. Blank reference classes in PeruPhyto have zero support. Source CONFUSION_COUNTS.csv.
- [Vector PDF](Figures/06_model_architecture.pdf). The full attention block adds channel and spatial gating. The channel-only model removes spatial attention. Quantization changes numeric representation in the classifier. Source ARCHITECTURE_FACTS.csv.

Poster boundary. Use these figures as development evidence. The original poster and editable source await a final results freeze and author approval.
