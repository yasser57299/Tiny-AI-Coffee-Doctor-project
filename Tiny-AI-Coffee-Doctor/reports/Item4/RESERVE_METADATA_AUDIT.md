# Item 2 reserved split eligibility

The GitHub summary and two local byte-identical private manifests match seed 42 and counts 2,646 train, 552 validation and 558 reserve. The manifest is the JMuBEN/JMuBEN2 provisional digital-image split. It is a plausible referent for the supervisor's request, separate from the BRACOL publisher identity audit. Availability and counts do not establish the intended final split.

The overlap table records each checked manifest, its SHA-256, metadata coverage and number of unique reserve rows with a match. The scan found zero exact byte, decoded-pixel or identical recorded member matches in the audited role manifests. For historical Item 2 train plus validation, 56 reserve images have canonical pHash Hamming distance <=2 to a comparator, 91 at <=4 and 164 at <=8. These are distinct reserve images with a nearest match, not the same statistic as the archived count of 41 review pairs. Historical effective training/validation show the same 56/91/164 counts. Matched training, validation, shared INT8 calibration and the examined BRACOL/PeruPhyto development registries produced no pHash candidates at <=8.

The source archive contains repeated digital files and possible transformations. pHash is a candidate screen and can miss crops, edits or derived photos. An overlapping parent photo is not established without a source identity or direct reviewed provenance. Later stage records lacking pixel/perceptual fingerprints cannot clear those checks. Missing authoritative original-photo, plant and acquisition lineage prevents certification of an untouched independent subset. No reserved image was decoded, scored or silently removed.

Supervisor question: Did you intend the 558-image JMuBEN/JMuBEN2 seed-42 reserve, and given unresolved original-photo lineage and 56 close historical train/validation matches, should it remain a provisional audit set or should we use a newly documented independent split?

Published aggregate source: https://github.com/yasser57299/Tiny-AI-Coffee-Doctor-project/blob/main/Tiny-AI-Coffee-Doctor/reports/Item2/evidence/split_summary.json
