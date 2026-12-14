# Operating interruptions, research decision

14 December 2026 · [Frozen design and algorithm](WARM_PROTOCOL.md) · [Generated results](warm_v1/report.md) · [Prior art](EVIDENCE.md) · [Previous pilot](PUBLIC_FINDINGS.md)

**Keep Phase 12 on hold for independent replication.** The follow-up establishes that a telemetry interruption can alter a timer decision after the controller has already been receiving fresh packets. It also demonstrates a computational benefit for compact matching of long windows on two specific traces. The end-to-end performance criterion failed. Neither general runtime superiority nor better signal control is established.

## What changed after the cold-start pilot

The [RESCO inputs](EXTERNAL_PROTOCOL.md), two chosen signals and controller stayed fixed. A separate experiment started SUMO later in the supplied hour, allowed 90 seconds of native timing and then ran the receiver for 30 healthy ticks before the first eligible interruption. All six blocks included every prespecified onset, duration and mode. These are resets with later traffic departures, not snapshots of uninterrupted operation from the start of the hour. SUMO omits earlier scheduled departures. Each time period used one seed per network, so period effects cannot be separated from seed effects.

The exhaustive campaign covered 10,800 operating windows and six healthy references. All 54 timed method/block/repetition combinations recovered their complete reference tables. All three methods used 13 runs per complete pass. They select the same action classes, making an incremental reduction in simulation count an unsuitable claim for the tree. Even nominal-only elimination would require just 256 simulations here, calculated as six references plus the 250 changed windows. Most windows were insensitive.

**Sensitivity passed, with limited independent evidence.** Changes occurred in two of three Cologne periods and one of three Ingolstadt periods. Of the changed cases, 122 involved loss and 128 involved added delay. The [exploratory first-decision breakdown](warm_v1/decisions.csv) reduces the 250 overlapping cases to just three block/tick combinations. In each, the healthy count exceeded the shortening threshold by one vehicle. A held or delayed reading at or below that threshold prevented the cut. Positive-onset cases therefore can matter even after priming. This mechanism is tied to a strict threshold and the particular signal plans.

Queue exposure decreased in 232 windows, increased in 18 and otherwise stayed constant. An interruption that prevents early termination can help the currently served approach. These local, censored differences cannot justify a policy of dropping packets or establish any network-wide benefit. There were 31–120 active vehicles at cutoff. Other signals stayed on native plans. This experiment does not test the previous learned controller or a deployment.

## Which cost improved

The segment tree and lag tables locate the first incompatible reading without scanning each duration. At a 900-second cap, compact matching on the two healthy traces took a pooled 6.85 ms versus 133.93 ms for shared-prefix replay and 280.89 ms for pilot Atlas. The approximately 19.5-fold ratio versus prefix applies solely to computing interval bounds, including index construction. No long impaired trajectories were simulated. Each larger duration cap admits fewer starting ticks, so comparisons across methods at a fixed cap are more informative than absolute time trends across caps. The advantage was absent at ten seconds.

On the 1–10 second physical grid, pooled complete times were 1.509 s for the tree, 1.478 s for shared-prefix replay and 1.567 s for the pilot scan. These are sums of medians with mapping and report encoding. The first prefix repetition took substantially longer than the other two in the first block. All timings remain in [the repeat data](warm_v1/times.csv). Host noise and the small number of paired simulations limit interpretation. The 10% margin against both comparators was missed. Use prefix replay as the simpler default for this short grid. Reserve the tree for compact long-duration queries.

## Quality checks and limitations

- [Verification record](warm_v1/verification.json). The raw census was run at `0288787`. The paired and scaling code was committed at `84db114` after the reference started, with the approach and endpoints already fixed at `8242941`. The grouped code never loads reference data. Original public pilot and Phase 11 files were left intact.
- The checker independently assigns packets to delivery slots, resolves simultaneous arrivals by generation time, recomputes timer decisions and queue integrals, checks priming and compares every duration band with actual exhaustive action membership. Phase/lane/event digests, active and pending counts and arrivals/departures match for recovered cases. The adapter and underlying simulator are shared. This cannot detect every common modelling error.
- The existing conflicting-green warning recurred on an unmodified Ingolstadt background signal. SUMO also reported two emergency braking events on the longer healthy Ingolstadt trace, at simulation times 59834 and 60471. No collision or teleport stop fired. libsumo warned about optional PyArrow compatibility. The study used no Arrow APIs. None of these checks establishes safe signal timing.
- Six blocks share two demand files. No nested window, timing repeat or startup replay supplies an independent traffic day. No significance test or probability of real faults is inferred.

## Reproduction and next decision

Run the [three experiments](WARM_PROTOCOL.md) with unused paths or extract the preserved local archive to a fresh directory. Use the corresponding three raw paths below. The checker requires no SUMO simulation. The export directory must be new.

```powershell
python scripts/check_warm.py results/outage_atlas/warm_ref_001 results/outage_atlas/warm_grouped_001 results/outage_atlas/warm_scaling_001 --export results/outage_atlas/warm_check_new
```

The [compressed table](warm_v1/outcomes.csv.gz) preserves the 10,806 case outcomes and representative labels without third-party input files. Read case and representative as start-length-extra text, where extra zero means loss and all-zero identifies healthy. Preserve the 130-character actions field as text. The local `results/outage_atlas/warm_001_audit.zip` contains raw traces, manifests, inventory digests and warning logs. Its SHA-256 is `bc7effa2e76d4eeee61299cc555b6e0050f2c2fde9ac1d33af199c7908ee06a6`. All 152 archive entries matched their source bytes. A temporary-directory restore regenerated the seven published evidence files byte for byte on this host.

The next useful check is a clean-machine rerun by another investigator. Compare the decompressed case table, action classes, queue differences, warnings and timing criteria. Retain differing timings and diagnose any trajectory discrepancies before making claims. A new research campaign would need independent demand days and more controllers. No such campaign or Phase 12 drafting was started. The [prior-art review](EVIDENCE.md) explains why decision agreement, segment trees and trace reuse alone do not support a priority claim.
