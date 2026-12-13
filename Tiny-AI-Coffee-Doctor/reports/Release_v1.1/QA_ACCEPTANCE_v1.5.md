# Phase 18 application QA

Release v1.5 contains application v17.3 and the existing M2 Recovery v15 model. The app displays a coffee-leaf scope warning, accepts photos up to a bounded 40-megapixel limit and returns explicit busy responses. The original 16 MiB upload cap and scientific preprocessing still apply. The size correction allows the original 6112 × 6112 development JPEG files to be compared without re-encoding.

All 1,217 approved frozen development-image requests and 100 prespecified browser uploads completed and matched the selected model. The Windows CPU robustness, responsive, installation and optional severity software checks passed. The monitored load run returned 200 or explicit 503 on all 760 requests. A separate eight-client fresh-connection burst had two localhost timeouts. The package is a release candidate with this stress limitation recorded. The sample remains development evidence. High scores can accompany errors. The severity checks cover software mappings and one real software inference, with no claim of severity accuracy.

The public release contains aggregate technical evidence. The local browser gallery and image-level logs are retained separately. See the [reproducibility guide](REPRODUCIBILITY.md), [verified research results](RESULTS.md), and [v1.3 technical audit](TECHNICAL_AUDIT_v1.3.md).
