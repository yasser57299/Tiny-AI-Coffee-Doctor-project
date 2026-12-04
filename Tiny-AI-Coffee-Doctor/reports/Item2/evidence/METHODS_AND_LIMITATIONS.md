# Tiny AI Coffee Doctor — Dataset Split Methods and Limitations

Dataset: JMuBEN and JMuBEN2 (five-class coffee-leaf image classification).
Original dataset sources:
- https://data.mendeley.com/datasets/t2r6rszp5c/1
- https://data.mendeley.com/datasets/tgv3zb82nd/1

We loaded the previous full-image audit, verified the source ZIP size and membership,
and independently checked a deterministic sample of cached SHA-256 digests.
We retained one representative per exact file and decoded-pixel hash, without
deleting or changing the original files. We quarantined any identical canonical
perceptual signature shared by different class labels. We assigned identical
canonical perceptual signatures in a class to the same group, then assigned
groups to train, validation, and reserved test partitions with a fixed seed.
We checked that neither exact hashes nor detected groups cross partitions.
We also saved near-perceptual-hash cross-split pairs for manual review.

LIMITATIONS: Byte/pixel duplicates are not equivalent to original-photo lineage.
Distinct image bytes may be transformations or crops of one underlying original.
Perceptual hashes are imperfect and may both miss variants and group unrelated
photographs. Until original-to-augmentation lineage is verified, all partitions
are PROVISIONAL, and accuracy on them cannot be reported as independently
measured real-world generalization. Use an external-photo test set and document
its data collection and labeling before final claims. Keep the provisional test
subset untouched during hyperparameter/model selection.

Do not train on all repeated copies, because the many duplicates may distort
class frequency, optimization, and evaluation. If applying augmentation,
apply it online to TRAIN samples only, never to validation/test samples.
