# Public-network pilot decision, 14 December 2026

**Hold Phase 12.** Exact recovery worked on the specified grid. Neither predeclared research criterion passed. The defensible question for a follow-up is how efficiently one can identify *when* a telemetry interruption first changes a signal decision, including during normal operation.

[Protocol frozen at 313aa15](EXTERNAL_PROTOCOL.md) · [Generated report](public_v1/report.md) · [Per-case records](public_v1/cases.csv) · [Exploratory diagnostic](public_v1/diagnostic.csv) · [Runner at 4bef4dd](https://github.com/AryanK07/Robust-Multi-Agent-Traffic-Signal-Control-under-Packet-Loss-and-Delay/tree/4bef4ddbea3d67676cac584c52c561a2287954ee)

## What the comparison established

The ten blocks cover 1,200 impaired windows and ten healthy references. Including repeats and controls, all arms together invoked SUMO 1,471 times. Exhaustive comparison found no difference in accepted timer changes, observed trace digests or recorded traffic metrics. All four negative-control blocks had one class each. This checks a finite campaign at one receiver per city. The digest covers observed lanes, signal phases and event data, not every vehicle's complete state.

In the six downstream-sensitive blocks, Atlas and direct replay each needed 24 simulations versus 726 exhaustive, 66 nominal-only and 35 with onset-and-mode reuse. Both recovered the same outcomes. Atlas took 1.960 s against 1.941 s for replay, by the prespecified sum of block medians. A gap this small on one machine cannot establish a speed ranking. The requirement was a 10% reduction and a reduction in both cities. The stronger comparator matters because both algorithms can reuse changed trajectories.

**Why the counts agree.** For a representative, the first and last healthy mismatches must both lie inside any matching interruption. Replay then checks the affected ticks one window at a time. The indexed method uses the last required mismatch as a lower bound on duration and the first failure under continuing impairment as an upper bound. Both accept the same candidates. Starting with the same healthy trace and removing the same matches leaves the same next representative by induction. Simulation count cannot distinguish these methods under this contract.

For trace length T, S onset/mode pairs and lengths 1 through L, the shared healthy index takes O(T) time. The specific independent-window replay implementation can check O(S L²) affected ticks per representative. The indexed scan checks O(S L), plus output expansion. An incremental replay that shares prefixes could also attain linear scanning. On the dense healthy-only grid, replay took 11.67–12.74 times as long as Atlas to match cases. This diagnostic excludes SUMO, uses the specified replay implementation and cannot establish an end-to-end gain.

## Why the sensitivity result is fragile

All 60 changed cases were in Cologne at onset zero. All first differences occurred at the first tick. There was one halted vehicle on each side and two vehicles counted downstream across all three seeds. With fresh data, twice the queue difference was zero and the receiver shortened green because 0 < 2. With a dropped or delayed first message the empty cache supplied zero. The strict comparison failed. The 60 cases thus share the same initial decision mechanism. The 600 positive-onset cases across both cities produced no action changes. Queue exposure decreased in 31 changed cases and increased in 29. These related cases do not support an estimate of typical harm.

**Exploratory diagnosis after the pilot.** Replaying the packet calendar on each healthy trace until the first different action gives nested counts. Of 360 Cologne windows, 294 altered a count, 121 did so when shortening was permitted, and 60 crossed the decision threshold. In Ingolstadt the corresponding counts were 260, 20 and zero. A changed packet often arrived when the timer or competing queue ruled out action. There was no evidence of a failed channel in these checks.

To examine the 20-second onset spacing, the checker also screened all unsampled integer onsets from 1 through 130 admitting ten ticks, retaining the original durations and modes. It predicts 235 first divergences in Cologne and 31 in Ingolstadt among 7,500 additional windows per city. These are post hoc predictions on the same six healthy traces. There are no new physical rollouts or measured queue outcomes for those windows. The simulator and healthy trace can be treated as identical only up to the first different action.

## Limits and next decision

- The RESCO files supply geometry and demand. This pilot does not implement the RESCO scoring protocol. SUMO reported an unsafe green conflict on an unmodified Ingolstadt background program at startup. The log contains 637 repetitions of that warning. No monitored collision or teleport triggered the stop rule. This evidence cannot validate signal safety.
- Seeds vary microscopic behaviour on the same two demand files. Observations cover 140 seconds after a 60-second warm-up, with 61–93 vehicles still active at cutoff. Use the stopped-vehicle integral as a local exposure measure. A change cannot be interpreted as completed-trip waiting or system-wide benefit.
- The 120 conditions within a block, shared decision boundaries and timing repeats are dependent. There is no significance test or independent-day inference here. The small, balanced grid has no inferred field probabilities.
- Retain the failed criteria. A separate follow-up should populate the cache during warm-up, distinguish restart from operating interruptions, and cover every eligible integer onset on independent traffic periods. Reserve the current traces for development. Preselect periods by a time rule, including quiet periods, and verify predictions with fresh exhaustive rollouts. Compare with shared-prefix replay and charge all indexing, reporting and simulator costs. Freeze the protocol and resource budget before collecting new results. Do not choose only predicted-sensitive windows.
- If operating interruptions still rarely change actions, report that boundary and keep the contribution limited to exact offline diagnosis. Study scaling separately from traffic impact. Seek independent reproduction and a closer prior-art review before any priority claim.

## Audit trail

The local raw inventory and native warning log are preserved separately from Git under `results/outage_atlas/`. The local archive `public_001_audit.zip` includes the run directory and warning log, with SHA-256 `e38553a1cc3d680d0620b781b089e4c37f6eaf79a4fe0830d66c1d6a87bc0578`. Each of its 88 entries was read back and compared with source bytes. The Git evidence contains generated case rows, timing repeats, digests and decision rules. It excludes the third-party demand and network files. Use the [reproduction instructions](EXTERNAL_PROTOCOL.md) to regenerate a fresh study or check the preserved directory directly.

```powershell
python scripts/check_external.py results/outage_atlas/public_001
python scripts/check_external.py results/outage_atlas/public_001 --export results/outage_atlas/new_verified_export
```

The checker verifies the 86 inventory entries, block plan, stored assignments, timer decisions via the event calendar, queue integrals, interval memberships and aggregate gates. Its inventory is a consistency check, not independent authentication. The checker shares code with the runner. A second laboratory has not replicated this pilot.
