# Phase 12 working draft and observation-window audit

14 December 2026. The author-review draft uses the [reviewed evidence](CLEAN_REVIEW.md) at `aa99af3`. Manuscript text, PDF and editable sources remain local to avoid releasing a preprint. This note records the analysis used to prepare the exhibits. No experiments were rerun or selected during drafting.

## Correction to the description of follow-up

The [operating protocol](WARM_PROTOCOL.md) specifies both a 130-tick horizon with starts 30–119 and lengths 1–10, and at least ten recovery ticks. Those specifications conflict. For a case starting at s and lasting L ticks, recovery begins at s + L. Counting the first fresh decision gives 130 − s − L recorded recovery ticks. The last ten-tick burst ends at 129, leaving just tick 129. The earliest one-tick burst leaves 99 ticks.

The [exporter](../../scripts/paper_atlas.py) checks the length of each recorded sequence, matches it to the same block's healthy sequence and counts short follow-up from the case labels. There are 45 start-length pairs below ten recovery ticks per mode and block. Across both modes this affects 540 of 10,800 operating windows and 720 of 14,400 transfer windows. The transfer design uses the same grid. The ten-tick minimum appeared in the operating protocol. None of these 1,260 short-follow-up windows changed an accepted action within the recorded horizon.

This retrospective check leaves every case in place. The interval proof and exact comparisons up to the recorded horizon remain applicable. The archive cannot support a claim of a uniformly observed ten-tick recovery period. Any later study requiring that period for the same grid would need to specify at least 139 ticks before data collection. All original protocols, seeds and outcomes remain frozen.

## Exhibit provenance

- Table 1 groups adjacent durations by recorded intervention sequence for Ingolstadt7 at offset 300 s and loss onset 105. This example was selected retrospectively to illustrate several boundaries. Queue exposure comes from [operating cases](warm_v1/outcomes.csv.gz).
- Table 2 counts unique strings within each scenario and controller, changes relative to the healthy case and distinct first differences. It uses the operating cases and [transfer cases](transfer_v1/cases.csv.gz).
- Table 3 sums per-city medians of compact matching including preparation for each cap. The [original timings](boundary_v1/scaling.csv) and [same-host repeat](review_v1/clean_run.zip) remain separate. Printed times use decimal rounding to the nearest microsecond, with halves rounded up.
- The [figure generator](../../scripts/plot_atlas_review.py) uses the [release sources](RELEASE.md) at 300 dpi. Figure 1 includes inactive controls. Figure 2 separates compact matching from complete evaluation. The pre-existing review command retains its 150 dpi default.

## Rebuild

Use the [locked environment](RELEASE.md) at the current research branch with fresh paths.

```powershell
python scripts/review_atlas.py results/outage_atlas/paper_review
python scripts/paper_atlas.py results/outage_atlas/paper_review results/outage_atlas/paper_assets
python -m pytest -q tests/test_paper_atlas.py tests/test_review_atlas.py
```

The output contains `data.json`, `numbers.tex` and two PNG files in `figures/`. A second export from independently restored archives matched all four files byte for byte on the same host. This checks generation consistency. An independent scientific review is still pending.

Before submission the authors should assess the theorem against [prior work](PRIOR_ART.md), review the reported discrepancy, revise the working text and confirm author contributions, affiliations, declarations, licensing and [venue requirements](VENUE_REVIEW.md). The draft records AI assistance in literature review, implementation, analysis, visualization and writing. No venue, authorship, public manuscript release or submission is finalized.
