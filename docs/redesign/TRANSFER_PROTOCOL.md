# Two-controller transfer test, 14 December 2026

This separate prospective test follows [the warmed receiver study](WARM_FINDINGS.md). Its question is whether exact class recovery transfers to a different signal decision and different periods. It leaves prior records and their criteria unchanged. The automated Ubuntu reproduction of 5da0b05 is a separate experiment on the old time periods.

## Fixed design

Use the [pinned RESCO inputs and target lights](EXTERNAL_PROTOCOL.md) and [transfer configuration](../../configs/atlas_transfer.yaml). The two start offsets, 600 and 1200 seconds, fill the gaps between earlier physical grids. Simulate [600,820) and [1200,1420) relative to each file's begin. Neither overlaps the earlier startup pilot, operating grids or long traces. Use the prescribed new seed for each period with both controllers on each network. Do not select periods by observed traffic. Four paired city-periods still share the same two demand files. They are neither independent days nor sufficient for population inference.

Each simulation resets, discards earlier scheduled departures, uses native signals for 90 s, then runs its controller for 130 s. All 30 initial controlled ticks receive healthy samples. For every start 30 through 119 and length 1 through 10 inclusive, drop packets or add four seconds of delay under the [single-link contract](PROTOCOL.md). No filtering. Each of eight blocks includes 1,800 interruptions and one healthy reference, for 14,408 exhaustive simulations. Compare every intervention only with that controller's own healthy run. No new training or tuning.

## Controllers

Use identical measurements of halted vehicles on served and opposed incoming lanes (A and B) and the received downstream count z. Retain native order, yellow phases and the five-second minimum. Use the same binary decision abstraction with one deterministic timer target per eligible tick. No rejected request modifies subsequent state.

- **Cut** is the previous controller. Given green without yellow, at least one stopped opponent and more than one second remaining, set one second remaining if z > 2(A−B).
- **Extend** acts at the last second of a green without yellow. If the original phase has not passed its nominal duration, allow a single four-second extension when z < 2(A−B). Set five seconds remaining, then disallow another extension for that phase using elapsed time and the nominal program duration. The two strict comparisons both preserve a hold on ties. The four-second increment is a fixed illustrative intervention, not an optimized duration.

This is an opposing decision at a different eligible instant. It uses the same affine threshold family. The earlier inverse proof applies because a matching accepted-action sequence fixes timer state and target, and only the comparison direction changes. Require readback and phase progression checks. Validate the earlier mode on original development data before using it. Verify extension acceptance and lockout separately. Retain background signal warnings. Abort and preserve errors on collision, teleportation, inconsistent control or audit mismatch.

## Evidence and decisions

Freeze before observing new traffic. First run all references with up to eight independent processes. Independently run the three existing grouping methods once each in seeded order, without access to oracle outputs. Preserve traces, case maps, interval assignments, simulator observations, warnings and versions. No new runtime superiority test. Count calls per method and separately report how many healthy actions each controller actually takes. A full comparison requires **zero discrepancies** in recovered actions, phase/lane/event digests, queue exposure, counts, and all bands and classes. Verify recorded decisions with an independently reconstructed delivery schedule. One representative per action class per block is required.

Separately ask whether both controllers have at least one changed action under an operating interruption in **each** city. Count and retain null blocks. If a controller never acts or never changes, distinguish inactive operation or trivial recovery from evidence of nontrivial transfer. Report affected windows by mode, distinct block/tick first divergences, queue exposure change direction and range, and eligible ticks with altered input. Timing repeats and related windows do not support independent probability estimates. No assertion of controller superiority, field benefit, publication readiness or novelty.

## Run the locked design

Protocol commit `f330f9a`. Use the existing research environment and fresh output names. The original mode remains the default in the shared SUMO adapter. The new opt-in mode uses the opposite strict comparison and an explicit remaining-time target. The boolean comparison direction in a frame selects the inequality, while the native phase comes from SUMO.

```powershell
python scripts/run_external.py --fetch
python scripts/run_transfer.py --output results/outage_atlas/transfer_001 2> results/outage_atlas/transfer_001.stderr.log
python scripts/check_transfer.py results/outage_atlas/transfer_001 --export results/outage_atlas/transfer_checked_new
```

The checker verifies inventory hashes, reconstructs packet delivery slots, checks every timer update and lockout, compares class membership with the full census, and exports the tables. The cases file is gzip-compressed CSV. Read case, representative and actions as text. Each timer write records controlled tick, native phase index, elapsed time, nominal duration, remaining time before and after. Count exposed windows only through first divergence so later consequences cannot masquerade as causes.
