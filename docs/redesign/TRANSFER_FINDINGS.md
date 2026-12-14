# Transfer test decision, 14 December 2026

**Exact recovery passed. Sensitivity across both controllers and cities failed.** The new periods support a claim about recovering simulation results under a restricted deterministic model. They provide little evidence that communication changes operational decisions across different control rules.

[Prospective design](TRANSFER_PROTOCOL.md) · [Generated results](transfer_v1/report.md) · [Full case table](transfer_v1/cases.csv.gz) · [Earlier cross-machine reproduction](REPRODUCTION_RESULT.md)

## Measured results

Each of the three grouping methods independently used 12 simulations to recover the 14,408 exhaustive records, including eight healthy references. Seven of the eight blocks contained only one action sequence. Much of the reduction is therefore explained by insensitivity. The three methods have identical simulation counts by construction when they recover all classes. This study did not test speed superiority.

All 166 changes occurred with green shortening in the second Cologne period. Loss and four-second delay accounted for 83 each. The first differences occurred at just two controlled ticks, 53 and 82. In both, the interruption prevented the healthy timer adjustment. Many overlapping windows share these decisions. The 166 cases do not constitute 166 independent demonstrations.

Local stopped-vehicle exposure rose by 3 to 47 vehicle-seconds in these cases. No other window changed exposure. The earlier [operating study](WARM_FINDINGS.md) included both increases and decreases. These effects depend on the period, decisions and finite observation horizon. At cutoff 48–78 vehicles were still active. Local exposure is not total trip delay.

## Why the extension rule did nothing

The extension rule received a changed count on an eligible tick in 681 windows. It issued zero extensions in the new healthy or impaired cases. A separate regression test on an earlier Ingolstadt period observed a real four-second extension and subsequent lockout.

The [post hoc eligibility check](transfer_v1/eligibility.csv) explains the null result. An extension needs a downstream count strictly below twice the difference between served and opposed queues. At all 15 eligible ticks across the four healthy traces the served queue was no larger than the opposed queue. The threshold was therefore zero or negative. A vehicle count cannot cross below that threshold. No message could trigger the first extension on these traces, even if its value were arbitrarily stale.

This diagnostic was added after inspecting the null result. The column `count_sensitive` asks only whether any nonnegative integer could change the decision at that tick. Physical reachability and the particular interruption grid impose further restrictions. The evidence for the extension controller is limited to correct recovery of an invariant response. It cannot validate recovery of an altered extension trajectory.

## Scope and integrity

- The two unused offsets per city share the original demand files. A period and seed are paired, with no independent traffic days. The second controller changes the direction and timing of the comparison within one threshold family.
- The unmodified Ingolstadt background signal warning recurred. A repeated emergency braking warning at simulation time 58821 occurred 21 seconds after the second Ingolstadt reset, during native warm-up before either rule or any interruption was active. Repeated resets explain the repeated warning. There was no monitored collision or teleport stop. No field safety claim follows. The optional PyArrow warning also recurred. The study did not use Arrow.
- Protocol `f330f9a`, simulation code `0697814`. The first checker invocation wrote the UTF-8 files and then failed to print a Greek character on a Windows console. Console output now uses a short ASCII summary. The correction affected no simulation, eligibility rule or raw data. The final checker verifies 122 inventory entries and re-creates the evidence from disk.
- The local archive `results/outage_atlas/transfer_001_audit.zip` has SHA-256 `6e847e5428440931298f30a4e72a486b579bd84b7b6e303eaf6e2d1efd7f7f52`. All 124 entries matched the source bytes. See [reproduction commands](TRANSFER_PROTOCOL.md). The separate hosted Ubuntu reproduction applies to the earlier study only.

## Recommendation before Phase 12

Keep the primary contribution focused on exact offline classification and the measured cost of compact matching. Preserve the inactive extension result. For a stronger claim across controllers, first test an independently specified scenario in which an extension is physically possible and the two sides of the decision threshold are exercised. A deterministic boundary fixture can test correctness but cannot estimate real-world frequency. Reserve independent traffic days for any external efficacy study. Do not select demand periods or thresholds by seeking a positive outcome on this test set. A separate investigator has yet to replicate the work.
