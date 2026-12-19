# Research evidence supplement

This directory compares lightweight coffee-leaf classifiers on frozen development cohorts. It adds the no-attention selective INT8 QDQ baseline, a deterministic training-majority control and MobileNetV2 trained with matched data and seeds.

BRACOL has 219 development examples with five supported reference classes. PeruPhyto has 998 development examples and averages two supported reference classes. All models output five classes. Predictions outside the supported reference set count as errors.

| Configuration | BRACOL macro-F1 mean ± SD (%) | PeruPhyto macro-F1 mean ± SD (%) |
|---|---:|---:|
| MobileNetV3-Small FP32 | 81.42 ± 0.80 | 69.40 ± 10.99 |
| MobileNetV3-Small + CBAM FP32 | 81.07 ± 0.92 | 71.11 ± 19.40 |
| MobileNetV3-Small + CBAM selective INT8 QDQ | 80.81 ± 1.46 | 71.25 ± 19.11 |
| MobileNetV3-Small + channel attention FP32 | 81.00 ± 2.56 | 68.89 ± 11.48 |
| MobileNetV3-Small selective INT8 QDQ | 81.44 ± 0.80 | 69.58 ± 10.46 |
| MobileNetV2 FP32 | 87.95 ± 3.76 | 77.17 ± 23.08 |
| Training-only majority | 7.43 (deterministic) | 0.00 (deterministic) |

Publisher BRACOL identity metadata revealed earlier development exposure. The supervisor has yet to designate the exact reserved classification split. This revision scores only permitted development roles.

The replay configuration, efficiency table and raw timings describe the CPU repeat. The same synthetic tensor, eight isolated workers per graph, 50 warmups and 200 timed calls per worker were used. Seed 1407 is the efficiency reference. Use this directory's [benchmark worker](benchmark_memory.py) and verify authorized local graph hashes against FROZEN_MODEL_HASHES.csv. Macro-F1 SD is across seeds. The operation proxy is twice logical convolution/linear MACs. The generic final evaluation runner requires a separately approved test manifest and protocol seal. The university and conference manuscripts are maintained outside the public repository.

Recompute the released metric and CPU tables with the [standard-library evidence verifier](../Item4/REPRODUCIBILITY.md), which uses only aggregate counts and stored worker logs. Treat the original benchmark and controlled replay as separate sessions.


Subsequent approval and scoring applied only to the [502-image JMuBEN/JMuBEN2 reserve](../Final_Reserved_Test/README.md). This directory retains the prior development split and protocol record.
