# Data leakage audit | metadata only

**Decision: scoring suspended at the user's direction pending the supervisor's exact split.** The known publisher lineage is not interchangeable with a project classification holdout.

| Check | Verified finding |
|---|---|
| Candidate provenance | The original local BRACOL v1 ZIP directory and recorded freeze agree on a union of 331 whole-leaf identifiers. This is a conservative candidate set. The publisher segmentation and symptom tasks do not establish a canonical five-class final classification split. |
| Verified exposure in historical development inference | All 267 aliases in the old Phase 5 development manifest have matching SHA-256 in the saved prediction ledger. |
| Direct identity vs parent identity | 43 have a direct publisher segmentation-test whole-leaf identifier. Another 224 have an explicit numeric parent plus four crop-coordinate fields in a publisher symptom-test filename. Those 224 confirm parent lineage via metadata. They do not prove equality between the pixel content of a crop and its full leaf. No bare numeric-only suspect remains among the 267 exposed rows. |
| Training / validation | None of the 267 match raw or saved RGB pixel digests in the 2,607/529 archived historical train/validation manifests or the matched 2,934/219 train/selection partitions. No publisher identity is in the matched partitions. This does not erase earlier exposure or exclude all lineage-level leakage. |
| Near duplicates | Against the 2,934 training records, 267 candidates with saved canonical D4 pHash had zero matches at Hamming distance <=4. The minimum was 6. At the broader sensitivity cutoff <=8, 59 candidates had a neighbor. These are candidate similarities rather than confirmed duplicate plants. |
| Model selection and exploratory use | Matched checkpoint selection used the archived 219-image BRACOL validation role, with no exact linkage found. Earlier development scoring and a documented exploratory parity probe used publisher aliases before they were recognized. The 267 cannot be treated as uninspected or independent. |
| Remaining 64 | Seven segmentation identities and 57 coordinate-parent identities do not occur in the prior v12 scored manifest. No exact role link was found in the checked archives with available metadata. All 64 lack saved candidate pHashes in that source, and plant/date/field/camera lineage is incomplete. They are candidates for further supervisor-authorized audit, not a verified untouched subset. |
| Group scope | Numeric parent links establish a leaf alias where documented. The archive does not supply a stable, complete plant/farm/acquisition identifier. No presumed independent cross-plant subset was formed. |

The local row-by-row ledger indexes 267 archived development rows without printing protected filenames or sample labels. The publication proposal includes aggregate audit facts only. The metadata check does not authorize another external lockbox.
