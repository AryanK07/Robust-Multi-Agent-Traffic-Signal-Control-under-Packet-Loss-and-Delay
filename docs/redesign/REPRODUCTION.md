# Building, checking and extending Outage Atlas

For the subsequent two-city experiment use the [public pilot protocol](EXTERNAL_PROTOCOL.md)
and [disk audit](PUBLIC_FINDINGS.md). The environment and roadmap below
describe the earlier synthetic development study.

## Reproduce from a clean research branch

Measured environment Windows, Python 3.14, SUMO netconvert and libsumo 1.27.1, 18 logical processors and approximately 16 GB installed RAM. The study is sequential. No GPU, trained checkpoints, commercial solver or external data are required. Budget 4 CPU cores, 8 GB RAM and 1 GB free storage for the pilot as a planning estimate, not a measured minimum. Use version-matched SUMO binaries on PATH. On the host libsumo warned about optional PyArrow 25.0.1 vs compiled Arrow 23. No Arrow API is used. A clean locked environment avoids that optional dependency.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-research-lock.txt
python -m pip install -e . --no-deps
netconvert --version
python -m pytest -q
python -m compileall -q scripts src tests
python scripts/run_atlas.py --output results/outage_atlas/repro_direct
python scripts/run_atlas.py --fast --output results/outage_atlas/repro_fast
python scripts/check_atlas.py results/outage_atlas/repro_direct results/outage_atlas/repro_fast results/outage_atlas/repro_checked
```

The first census used commit a11714e. The fast runner and checker used 7a3f784. Current validation mode includes a mode label in the manifest. For a version-matched reconstruction, use separate clean checkouts of these commits, give the checker both absolute output paths, and use new output names. Never overwrite an existing directory. A failed run retains its partial output and failure traceback. Compare semantic metrics, not whole archive bytes across machines. SUMO XML headers, wall times and file paths can change. See [SUMO randomness](https://sumo.dlr.de/docs/Simulation/Randomness.html) and [tripinfo definitions](https://sumo.dlr.de/docs/Simulation/Output/TripInfo.html).

## Repository and data flow

|Path|Responsibility and dependencies|
|---|---|
|configs/outage_atlas.yaml|YAML inputs, development seeds and grid. Keep distinct protocol files for future studies|
|src/traffic_control/atlas/partition.py|Pure Python burst and frame types, inverse action logic and class enumeration. No simulator imports|
|src/traffic_control/atlas/corridor.py|Generates plain XML and a netconvert network, uses seeded departure jitter, schedules deliveries and steps libsumo. Reuses the verified tripinfo parser only|
|src/traffic_control/atlas/study.py|Pairs cases, times each arm, records interval witnesses, compares traces and generates summaries|
|scripts/run_atlas.py|Checks design, creates an exclusive directory, records provenance, runs the requested mode and hashes stored files|
|scripts/check_atlas.py|Reads two inventories, verifies every digest, recomputes direct trip metrics and checks expanded results. Uses NumPy and Matplotlib only to render the plot|
|tests/test_atlas*.py|Exhaustive short-state calendar tests, closed-loop feedback, invalid cases, real SUMO verification and standalone-mode regression|
|docs/redesign/evidence/|Small generated evidence selected for review. Full development and fast trees remain under ignored results/outage_atlas/ on the study host|

The synthetic demand consists of one vehicle per departure interval on each approach, jittered uniformly over the first half interval. Passenger speed deviation is 0.08 and car-following sigma zero. The 90 s release period yields 53 or 81 vehicles. There are no field observations. Timing comes from the simulator clock. Flow periods are experimental inputs, not calibrated capacity claims.

A block is one profile and seed. The validation output includes local, direct and grouped traces. Fast blocks contain representative folders directly. A case key is start-length-extra in seconds, extra zero denotes drop, and 0-0-0 is healthy. Each trace stores frames, traffic rows [four queues, count, two lamp strings, X switch, Y switch] and packets [latest generation, seen count, requested switch, request with healthy count at the same state]. Queue order is WX, AX, XY, CY. Frame t is the decision before the next simulated second. Vehicle-level tripinfo includes unfinished departures. The SHA-256 digest of traffic and canonicalized vehicle attributes excludes XML headers. Bands are inclusive per onset/extra pair, null if impossible. Cases record seconds of mean wait change versus healthy. Negative values mean less observed waiting. Each representative can stand in only for physical outcomes, never packet telemetry.

## Delivery roadmap

Assume two undergraduate developers contributing 8–10 hours each per week. The estimates below are forward planning for replication and hardening. They do not describe elapsed prototype construction time.

|Stage|Effort and difficulty|Dependency, exit check and contingency|
|---|---|---|
|Proof of concept, implemented|1 week, moderate|Inverse rule and short-state tests. Independent calendar must agree even at onset zero, recovery ties and delays past the horizon|
|Minimum viable prototype, implemented|1–2 weeks, moderate|Two real SUMO intersections, explicit guard timers, full enumeration. If libsumo unavailable, use the pinned environment before running live tests|
|Core research implementation, implemented|2 weeks, high|Grouped and standalone runners, integrity checker and per-case evidence. If a mismatch appears, disable reuse for that adapter and save the failing case|
|Advanced extensions, optional|2–4 weeks, high|Implement an adapter for real geometry and another deterministic controller. Re-derive constraints for additional state. Keep the validated single-link path independent|
|Experimental validation, next|3–5 weeks, high|Separate holdout design, matched independent demands, cost baselines and timing repetitions. Reduce the prespecified grid before collection if exhaustive comparison is unaffordable|
|Deployable offline tool, future|1–2 weeks, moderate|Pinned environment, operator guide, scenario validator, restore test on a second machine and read-only report export. Keep CLI delivery if a GUI fails|

## External validation design, proposed only

- Fix a public benchmark release and checksums, such as [RESCO](https://github.com/Pi-Star-Lab/RESCO) Ingolstadt and a second distinct network. Verify licenses, movement mapping and available demand. Predeclare the tested link set by geometry, without using outcome rankings. A different network requires an adapter. The current CLI accepts only its generated topology. If mapping fails, report that scope boundary and retain the synthetic result. A later agency partnership could align anonymized communication gaps with controller event logs, using [ATSPM](https://github.com/udotdevelopment/ATSPM) as a schema reference.
- Freeze disjoint calibration and held-out traffic days or seeds. Pair arrivals, vehicle behaviour and signal initialization. Include a local-only negative control, a downstream-aware rule, and a second deterministic fixed-history-free comparator. For each use exhaustive replay, nominal-only and onset-only reuse, and full grouping. Implement and time both intermediate baselines. Add a fixed-time signal control whose trace must be invariant. Measure waiting, departure delay, completion, throughput, stops, high-quantile delay, spillback and maximum red. Specify the queue/storage definitions, warm-up, drain horizon and treatment of uninserted vehicles before testing.
- Primary correctness requires zero false reuse, missing classes and outcome discrepancies on the entire independent grid. Test request-only grouping as a conservative ablation and compare accepted switches with simulator readback. Stress zero onset, late recovery, ties, short and long delays, near-saturation, high temporal sensitivity and the no-reuse worst case. Use buffered requests and unmodelled controller memory as deliberate unsupported examples. Fail closed to full replay when the contract cannot be checked.
- Primary cost endpoint is paired end-to-end time against the strongest exact baseline at equal reporting fidelity. Record process startup, I/O, inversion, CPU, peak memory and disk separately, repeat in randomized order and compare in-memory and file-backed variants. Preselect a useful speed threshold with the laboratory. Size the independent block count from pilot variability of paired log time ratios and a prespecified precision target. Repeated timings estimate host noise, never new traffic samples.
- Treat independent demand realizations as units, cluster repeated conditions within each, and report per-network estimates. Use paired log ratios with cluster bootstrap intervals for runtime on adequately many independent blocks, and a prespecified paired randomization test when exchangeability is justified. Adjust secondary inferential comparisons using Holm. If replication is inadequate, stay descriptive. Correctness on a finite grid is a census, not an inference of zero field risk. Model real outage rates only with independent link logs.
- Preserve manifests, source revisions, environment locks, failed runs, negative results, externally licensed inputs where permitted, timing data and generated reports. Require replication by a second person on a clean machine before any deployment recommendation. Keep manual review of assumptions and unsupported models visible in the operator guide.

**Main failure modes.** Physical agreement depends on deterministic paired resets, a newest-generation cache, and the absence of unrecorded state caused by rejected requests. Retransmission, recurrent policies, multiple faulty links, adaptive senders or continuously integrated age features can violate this proof. A general traffic network increases both observation cost and the number of distinct sequences. The present tool deliberately generates a closed known fixture. Arbitrary controllers cannot be plugged in under the same guarantee.
