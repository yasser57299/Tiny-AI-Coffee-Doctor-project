# Model, branding and screenshot provenance

The deployment is v17 with M2 Recovery v15 selective static INT8 QDQ. SHA-256 for M2 is `70297467ffa180973cdebc80089048776e6534a5cf704bf2e9ea477fbe99ab62`. The source is the verified M1 recovery FP32 graph. Quantization uses a 200-image training-only calibration list and targets the two classifier linear layers. The [app manifest](../../app/portable_demo_v17/model_manifest.json) records the model configuration and the optional four-level experimental severity model. The trial defaults to disease classification.

The approved user-supplied [Coffee Doctor PNG](../../app/portable_demo_v17/branding/approved-logo-original.png) is preserved byte for byte. Its SHA-256 is `11e0594a4f15ec6c2e427baa68c54a8c00457dc8917da169b4b1b72dd0306e0c`. Header WebP and favicon PNG are resized derivatives from that artwork. [v17 build verification](evidence/v17_build_verification.json)

The prediction captures contain leaf 1667 from the approved BRACOL development smoke-test sample. The leaf photo is credited to Renato A. Krohling, Guilherme J. M. Esgario and José A. Ventura, BRACOL v1, DOI 10.17632/yy2k5y8mxg.1. The photo is resized and displayed in the app screenshot. The [dataset record](https://data.mendeley.com/datasets/yy2k5y8mxg/1) lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Other captured pages show the verified app and results.

Selected comparator ONNX files appear in [models](models/), with [release hashes](evidence/selected_models.json). M2 and the optional severity graph appear once in the runnable app.
