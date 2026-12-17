# Item 3 | AI research reviewer notes

## Supported by the archive

- Seed-1407 M2 is 4,501,942 bytes versus 6,271,660 for M1 (28.22% smaller), with 1,564,551 learned positions and 55,579,266 convolution/linear MACs for both. The byte reduction is the clearest efficiency finding.
- M2 and M1 share a parent baseline within seed. The observed mean macro-F1 differences are -0.26 pp (BRACOL) and +0.14 pp (PeruPhyto). This supports describing them as close on the observed development cohorts.
- M0 has the lowest historical median warm CPU latency. M2 median is 1.918 ms versus M1 at 1.964 ms. M2 P95 is 2.463 ms versus M1 at 2.630 ms. The median gap is small relative to the measured quartile ranges. Memory includes the runtime process and arena rather than model tensors alone.

## Weak or unsupported

- M1 does not consistently improve over M0. Mean macro-F1 changes by -0.35 pp in BRACOL and +1.71 pp in PeruPhyto. The paired PeruPhyto differences (+13.31, +1.32, -9.50 pp) change sign. Three seeds and heterogeneous support leave substantial uncertainty.
- The spatial attention conclusion depends on seed and cohort. M1 minus E4 averages +0.07 pp on BRACOL (one positive seed) and +2.22 pp on PeruPhyto (two positive seeds). E4 estimates the effect of removing the spatial gate under the archived training recipe. E4 and M1 are separately fitted.
- Similar observed means do not demonstrate equivalence, and a small single-host timing gap does not establish a general CPU speedup.
- In the displayed BRACOL seed-1407 M2 matrix, Cercospora recall is 5/13. Rust, Phoma and other errors are interpretable through the count matrices. PeruPhyto contains no reference Miner, Cercospora or Phoma, so those class recalls are undefined there. Later external-photo failures suggest transfer limits and remain outside this comparison. No field diagnostic claim is supported.

## Fairness and next experiments

All models share frozen development roles, output labels and seed set. M2 calibration uses training only. Archived latency measures the same synthetic tensor and fixed runtime conditions. Group separation is checked within the archived manifest design. Cross-source near-duplicate risk and incomplete capture-group metadata remain possible. Related images, rare classes and one host constrain inference.

1. Collect prospective plant- and farm-disjoint field images with verified labels and a fixed protocol. Include all five classes and separately report source-level macro-F1 and class support.
2. Predefine noninferiority margins and add paired training seeds. Claim an effect only with uncertainty estimates based on seed pairs and appropriate source or plant groups.
3. Replay identical graphs on a second CPU and report warm call latency, end-to-end latency and peak working set separately. Verify actual optimized INT8 kernel coverage.

This document supplies reviewer feedback. Students should write and endorse the Results interpretation.
