# Operating interruptions, prospective follow-up v1

14 December 2026. Separate from the [cold-start pilot](PUBLIC_FINDINGS.md) and archived Phase 11. [Configuration](../../configs/atlas_warm.yaml). Freeze before examining new outcomes. No tuning or selection from this campaign.

## Questions and fixed design

1. Does a burst during ordinary operation change an accepted timer adjustment in each network? Require at least one changed sequence in each city. Report by time block and mode, including nulls. A second endpoint counts strict differences in the incoming stopped-vehicle integral. No direction of change is preferred.
2. Can an indexed search recover every observed class and outcome using one SUMO rollout per distinct action sequence? Require zero mismatched cases, incorrect bands, missed or duplicated classes and inconsistent simulator readbacks. Verify all windows via independent event-calendar delivery in fresh simulations.
3. Does indexing improve on shared-prefix replay? Preserve separate timing endpoints for complete physical evaluation and long-trace matching. Require at least 10% lower total wall time than both simpler methods and a reduction in both cities to motivate any end-to-end advantage study. For matching alone use the same rule at maximum length 900. Report all lengths. A matching gain cannot substitute for a physical evaluation gain.

Use the [previously pinned RESCO inputs, licenses, controller, chosen lights and warning policy](EXTERNAL_PROTOCOL.md). Start fresh SUMO processes or resets with begin offsets of 5, 15 and 25 minutes in each network. Each fixed seed is paired within a time block. These non-overlapping slices of the same supplied hour exclude the earlier pilot. Vehicles scheduled before the new begin are omitted by SUMO. No independent days or statistical population inference. Preserve the known Ingolstadt background warning. Abort and retain failed runs on detected collisions, teleportation, timer inconsistencies or correctness discrepancies. No silent replacements.

Each reset has 90 seconds of native timing, then 130 seconds of the downstream-aware receiver. The first 30 controlled ticks always receive healthy packets. The last received observation can legitimately be zero. At every integer tick 30–119 test every length 1–10 and loss or four additional seconds of delay. No filtering on traffic, timer or outcome. Allow at least ten recovery ticks. This is 1,800 windows plus a healthy reference per block. Record the whole controlled interval, including identical priming ticks. Check all phase/lane/event fingerprints, actions, active and pending counts, departures, arrivals and local queue exposure. Censor traffic at cutoff. Compare each case only to its paired reference. Keep the previous cold-start results separate.

## Algorithms and timing

A. Replay affected ticks once per onset/mode up to the longest queried duration, sharing prefixes, stopping at the first incompatible action. Use first/last healthy mismatches to reject incompatible complements. Use direct pressure thresholds and avoid per-length replay.

B. The pilot Atlas indexed interval scan, with its original accepted-action rule.

C. A new search using a range tree of the received counts compatible with each action. Locate the first violation under a held count once per start. For positive delay, combine its initial held prefix with a backward table of next mismatches for shifted samples. Use the same healthy mismatch constraints. This is a proposed application of established range searching. No priority claim.

For A–C run healthy first, then the lexicographically first uncovered window, independently in each arm, without oracle inputs. Same in-memory output for every method including full duration bands and expanded per-case outcome mapping. Three randomized sequential rounds within each block, no simultaneous oracle jobs. Include SUMO startup through close, observations, index construction, matching, expansion and JSON encoding of the case report. Exclude imports, disk writes, checks and input retrieval. Record CPU and wall time. Use sums of within-block medians. Run the entire exhaustive reference with four worker processes, recording its wall time separately. Never treat parallel versus serial timings as paired speed estimates. Work budget is six complete grids, three repetitions of each grouped method and two scaling traces. No additional training.

For the separate scaling diagnostic use a healthy-only simulation per city starting 30 minutes into the hour, native warm-up 90 seconds and 1,710 controlled ticks. Query all onsets from 30 admitting the full tested limit, both modes, lengths up to 10, 60, 300 and 900. Measure identical compact band outputs, with preprocessing and without SUMO or per-length expansion. Nine shuffled repeats per method and limit, medians per city. Verify equality. These longer windows have no measured impaired traffic outcomes. Stop this diagnostic separately if its simulator checks fail.

## Interpretation

Counts are a finite census of six paired blocks. Describe uncertainty through per-block results and timing spread. No independent-seed p-values, claims about delay reduction, conclusions about deployed safety or retrospective rewriting of prior gates. A replication on a second machine by another investigator and broader novelty review remain separate requirements. Retain manifests, versions, complete raw records and warnings under new names. The original campaign is immutable.

## Reproduction

Protocol commit `8242941`. Install the [pinned research environment](REPRODUCTION.md), then run from the repository root. Use fresh names for every directory and log. The reference uses four independent processes, and stores each observed frame and outcome in compressed JSON lines. The grouped processes must not read these files when choosing representatives.

```powershell
python scripts/run_external.py --fetch
python scripts/run_warm.py --output results/outage_atlas/warm_ref_001 2> results/outage_atlas/warm_ref_001.stderr.log
```

After the reference workers exit, run the comparison and scaling commands sequentially. Both commands select simulations from configuration and their own traces only.

```powershell
python scripts/run_warm_grouped.py --output results/outage_atlas/warm_grouped_001 2> results/outage_atlas/warm_grouped_001.stderr.log
python scripts/run_warm_scaling.py --output results/outage_atlas/warm_scaling_001 2> results/outage_atlas/warm_scaling_001.stderr.log
```

## Search argument

Write q for main minus side queue and z for the received integer count. On eligible main green, acceptance requires z ≥ q+1 and rejection requires z ≤ q. On eligible side green the corresponding constraints are z ≤ q−1 and z ≥ q. Ineligible ticks accept any count for a recorded hold. A segment tree stores intersections of these per-tick ranges. The earliest incompatible observation for a constant held count is found by skipping compatible subtrees and descending the first incompatible one. The initial hold uses the sample immediately before onset s.

For a delay d the held value applies up to but excluding s+d. Starting at s+d, a continuing burst supplies sample t−d at tick t. A right-to-left scan for each delay stores the next incompatible shifted observation. Use this table only if the held prefix survived until s+d. A failure at t sets upper length t−s because recovery precedes the decision at the endpoint. Healthy mismatches must lie inside the interruption, yielding the original lower length and feasibility test. Equal accepted decisions and paired deterministic resets imply identical physical history by induction under the [model contract](PROTOCOL.md).

With T ticks, S starts, D modes and length bound L per trace, prefix and pilot scans take O(T + SDL) time in the worst case for compact output. The tree takes O(T + DT + S log T + SD), including the shift tables. Storage is O(T + DT + SD). Small L, rapid disagreement and threshold costs may favour a direct scan. Expanding a dense map still costs Ω(SDL) entries. The implementation also scans pending cases for each representative. None of these indices changes the number of distinct trajectories under the same exact contract.
