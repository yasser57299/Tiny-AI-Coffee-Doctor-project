# Application verification | v17.4
Targeted software change only. M2 Recovery v15 graph 4,501,942 bytes (4.29 MiB), 1,564,551 parent parameters. One CPU session with sequential graph execution and one thread per pool. Logo, preprocessing, order, scores, optional severity default off and dependencies preserved. Portable bytes excluding environment 11,626,536 to 11,627,720. Additional models and dependencies 0 bytes.

## Admission and runtime
Two active requests remain. Up to six extra POST handlers wait up to 1.5 seconds before buffering an image. Excess requests get a bounded-body drain and retryable busy response. Connections have an eight-second inactivity timeout. Decode limit 40 MP and upload limit 16 MiB. Decoded images close in finally. This local threaded server does not impose a hard cap on all TCP threads. No public hosting recommended.

| Clients | Original successes / 32 | New run A / 32 | New run B / 32 | Original direct / 64 | New direct / 64 |
|---|---:|---:|---:|---:|---:|
|1|32|32|32|64|64|
|2|32|32|31|64|64|
|4|19|32|32|38|64|
|8|9|31|32|18|64|
|16 overload|4|17|16|—|—|

Initial synchronized loopback bursts used urllib and a 12 s timeout. Both new runs had one URLError at about 12 s (A at eight, B at two), consistent with a timeout but exception detail was unavailable. Direct HTTP repeat with connection-stage instrumentation and 5 s limit found three explicit connect timeouts on the original at four and none on the update. All other non-successes were controlled 503 busy responses. No observed crashes or mismatches. Intermittent failures remain unresolved. Each burst reused E001. No durability claim.

## Timing
Same host and single-session setup. One fresh process per run. 20 warmups, 200 timed calls on decoded E001 including preprocessing and softmax. First matched desktop CPU medians 4.23 / 4.55 ms (original/new). Second new run 4.23 ms. No demonstrated speedup. Browser click to visible median 27.04 / 28.22 ms including automation and excluding file selection. Peak Windows process working set during stress 90.00 / 90.77 MiB, full suite including a 12 MP image 223.77 / 223.80 MiB. Includes Python harness, excludes Chrome. Compare only within this setup.

## Chrome
Each desktop version had 89/89 accepted uploads matching all five original standalone scores and top label exactly with reset. Four expected rejections per desktop (invalid type, broken JPEG, oversized body, tiny image). The updated mobile viewport repeated five successful submissions and a corrupted file rejection. Localhost only, other browser requests blocked. This tests operation after installation without internet. It does not support shutting down the local server. Tested JPEG, PNG, WebP, all five BRACOL classes, 46 prior Phase 26 examples, unsupported subjects, quality variants, reset and Research navigation. Parity does not imply a correct diagnosis.

## Input screening experiment
Fixed 160 px RGB checks: grayscale mean >15, SD >8 and mean absolute vertical difference >1.5. Second rule also requires >8% pixels with G>1.03R and G>1.08B. Low cost, weak proxies for exposure, detail and foliage. No evidence that color identifies coffee. No extra pretrained network evaluated. Both error rates had to be <=5% in this pilot. No operating threshold was fitted.

|Rule|Development false accept|Development false reject|Evaluation false accept|Evaluation false reject|
|---|---:|---:|---:|---:|
|Quality|5/8|0/10|8/11|0/15|
|Quality + green|1/8|0/10|2/11|0/15|

Phase 11 BRACOL first two per class versus last three. Unsupported sets were distinct, with blank, dark, blurred and paired-leaf simulations per split, plus objects, people, grass, cars, beans, cup, animal and other foliage. Derivatives share parents within split. No independent field sample. Color accepted the evaluation potted plant and two-leaf composite. Neither rule shipped. The released app validates file constraints only. All 11 decodable unsupported evaluation cases received labels (11/11 false accepts if treated as an automatic gate). Warnings cannot prevent misuse. The pilot cannot bound real-world error.
