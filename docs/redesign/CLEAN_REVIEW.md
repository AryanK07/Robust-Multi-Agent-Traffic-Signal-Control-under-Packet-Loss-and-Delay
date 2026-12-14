# Clean checkout review and drafting decision

**14 December 2026.** A fresh, shallow clone of the GitHub research branch at `5ae7aadc7c6a9b98ab19baafe7bb248d752ce00d` was checked on the same Windows host in a separate Python environment. The package import resolved inside that clone. Its Git status stayed clean. This is a reproducibility test with shared code. Independent human review remains pending.

## Results

- CPython 3.14.0, Windows x64, SUMO netconvert and libsumo 1.27.1. The locked environment installed 24 pinned packages. Dependency checks and compilation passed. All 156 tests present at the candidate commit passed. The later regression test checks the saved repeat.
- The fresh fetch and second verification of all eight RESCO files passed. The earlier city campaigns were checked from archives. They were not rerun in SUMO during this review.
- The [offline audit](RELEASE.md) checked 413 entries across four original archives and regenerated 25 files, comparing logical content after gzip decompression and newline normalization. Both review PNGs matched byte for byte. The two hand examples printed the recorded switch and timer readbacks as expected.
- The first development check stopped because the operating exporter produces a plain CSV in addition to its tracked compressed copy. The checker now requires both to match. No recorded output or study criterion was changed.
- A bounded repeat used fresh physical resets for all four designed profiles. All 516 case rows matched the original, including actions at the deadline, observed digests, queue exposure and representative assignments. All 28 compressed physical data files matched after decompression, including exhaustive and representative trajectories. All seven classes, all 2,304 pair checks and the duration cuts matched. The checker tested all three grouped methods.
- The 576 fixed-onset trials passed output checks. The prespecified 900-tick compact criterion repeated. Summed city medians were 15.641 ms for the tree, 181.968 ms for prefix replay and 386.624 ms for pilot Atlas. See [original values](boundary_v1/report.md). Different machine load and timing noise are plausible explanations for variation. There is no causal test of those explanations here.
- **Short-cap ranking varied.** At ten ticks prefix replay had the lower original city medians. In the repeat the tree took 4.832 ms against 5.437 ms for prefix in Cologne, while prefix took 5.252 ms against 6.178 ms for the tree in Ingolstadt. Do not assert a fixed crossover. No new end-to-end timing claim follows. The earlier physical runtime criterion remains failed.

## Inspect the repeat

The [separate 47-entry bundle](review_v1/clean_run.zip) contains the repeated measurements and manifests. Its SHA-256 is `70d1de177f588041619f2fbf4c2f72516ed086dede59418cd6d96219336f255c`. This second archive preserves timing variability. It does not replace any original observation. Use the [release environment](RELEASE.md) and new output paths.

```powershell
python -m pytest -q tests/test_review_atlas.py
python -m zipfile -e docs/redesign/review_v1/clean_run.zip results/outage_atlas/repeat_review
python scripts/check_boundary.py results/outage_atlas/repeat_review/rc1_physical results/outage_atlas/repeat_review/rc1_fixed --export results/outage_atlas/repeat_report
```

## Recommendation

Proceed to a **human-led methods draft after explicit approval**. The [formal argument](FORMAL_ANALYSIS.md) provides a precise statement under a testable contract. The [comparison with prior work](PRIOR_ART.md) supports investigating that specific statement while leaving priority open. The archive can be regenerated and the demonstrated limits can be reported. The main scientific risk is that reviewers view the duration characterization as a simple corollary of earlier inverse methods. A broader speed, traffic-benefit or safety claim would exceed this evidence.

Use [SIMULATION as a provisional target](VENUE_REVIEW.md). Before submission, seek an independent reading of the theorem and artifact using the [review packet](REVIEW_PACKET.md), resolve project licensing and permissions, verify authorship and record material AI assistance. No outside reviewer was contacted. No paper was written or submitted.
