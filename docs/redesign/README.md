# Outage Atlas — Exact simulation reuse for traffic-signal telemetry interruptions

**[Publication roadmap](PUBLICATION_ROADMAP.md)** · Phase 12 working draft in review.

[Observation-window audit and manuscript exhibit sources](PHASE12_EVIDENCE.md)

[Review candidate and reproducibility commands](RELEASE.md) · [Investigator worksheet](REVIEW_PACKET.md)

**Week 3 findings.** [Clean checkout verification](CLEAN_REVIEW.md) ·
[Venue and claim assessment](VENUE_REVIEW.md). The short-cap timing
ranking varied in the repeat. The long-cap compact criterion repeated.

**Week 2 findings.** The [boundary study](BOUNDARY_FINDINGS.md) exercised
both extension directions on a designed crossing and measured the cost
of matching on fixed inputs. [Generated results](boundary_v1/report.md)

**Week 1 findings.** Read the [prior-art comparison](PRIOR_ART.md) and
[technical note](FORMAL_ANALYSIS.md). A longest burst identifies where
duration classes split at a fixed onset and fault mode. The archived
comparison is retrospective and supplies no new traffic measurements.

**Public-network follow-up.** The [transfer test](TRANSFER_FINDINGS.md) recovered
all outcomes but failed the sensitivity criterion across controllers.
The earlier [cross-machine reproduction](REPRODUCTION_RESULT.md) matched.

The [operating study](WARM_FINDINGS.md) detected
post-initialization changes on both networks. See the [generated report](warm_v1/report.md)
for the separate runtime and compact matching results.

**Update after public-network validation.** See the [pilot decision](PUBLIC_FINDINGS.md)
and [checked results](public_v1/report.md). The timing and utility criteria
failed. The earlier development decision below records why we ran this pilot.

**Decision, 14 December 2026.** Build an offline testing instrument for a traffic engineer deciding which communication interruptions merit replay and investigation. Its output is a reproducible table mapping interruption windows to executed service and traffic consequences. The research objective is cheaper, complete simulation coverage under an explicit model. The controller itself is replaceable within the model contract.

[Critical audit and eight-way selection](DECISION.md) · [Literature and novelty matrix](EVIDENCE.md) · [Predeclared experiment and proof](PROTOCOL.md) · [Measured comparison](evidence/report.md) · [Reproduction and next study](REPRODUCTION.md)

## Design abstract

Communication outages can change what a traffic controller sees without changing what its signals do. Exhaustive simulation repeats much of that work. Outage Atlas uses a completed rollout to derive the range of interruption durations that reproduce its accepted signal changes at each considered start time. It repeats this calculation on previously unseen behaviours. Under deterministic paired simulation, timestamp-based packet replacement and memoryless decisions subject to known timers, one representative suffices per distinct executed sequence. In a synthetic two-intersection development census, 26 representative simulations recovered the traffic outcomes of 1,158 exhaustive simulations including references. The result is bounded to the tested model. Open questions include performance under realistic phasing, controller memory, network-scale feedback and recorded communications.

## Problem, objectives and candidate contribution

Mean packet loss says little about whether a missing observation arrives at a decision that can change service. A maintenance analyst may need to distinguish a burst during mandatory green from one that changes a queue discharge, even if both last five seconds. Running every combination of start, duration, fault type, traffic seed and control policy creates a multiplicative simulation cost. The operational problem is to recover the entire specified map at lower cost, with no hidden skipped events.

The core hypothesis is that **a single affected link with newest-generation replacement permits exact interval inversion of executed decisions, including changed trajectories, and that the resulting reuse can save work beyond filtering only unchanged behaviour**. A single counterexample within the stated assumptions falsifies the implementation's exactness. A dense collection of unique trajectories can defeat its practical value even if exactness holds.

The research candidate is the conjunction of the interval derivation, legality of actuation, and reuse across onsets and modes on a feedback plant. Parameter synthesis and fault pruning predate this work. The new evidence is an explicit restricted construction and a checked measurement of its incremental benefit. The simulator wrapper, seeded traffic, files, plots, hashes and CLI support the experiment. They are not independent novelty claims. The [matrix](EVIDENCE.md) explains priority uncertainty.

## Architecture and algorithm

```mermaid
flowchart LR
  C[Fixed configuration and demand] --> P[SUMO corridor]
  P --> M[Count at receiving link]
  M --> Q[Timestamped delivery calendar]
  Q --> U[Upstream queue comparison]
  P --> Y[Downstream local control]
  U --> G[Green and yellow constraints]
  Y --> G
  G --> P
  G --> R[Accepted transitions and observed traffic]
  R --> I[Duration intervals on this trace]
  I --> S[Select first uncovered window]
  S -->|fresh reset| P
  I --> A[Case to representative map]
  A --> V[Independent exhaustive comparison]
```

1. Generate two signalized, one-way crossings with two conflicting through movements per junction. West traffic traverses X, the 90 m connector, then Y. Side streets have separate sources and exits. Simulate from reset with fixed demand and seed. No turn inference is needed.
2. At each integer second, sample last-step queues and connector vehicle count. The downstream observer sends its count to X. Model one contiguous loss or extra-delay burst, then deliver the newest available generation. Explicit packet scheduling handles ties and late packets. Vehicle dynamics advance twice per second.
3. At X compare main queue minus received count with side queue. At Y use the local queues. Hold ties. Apply a five-second minimum green and three seconds of yellow. Record accepted switches at both lights and the light states sent to SUMO. The pilot assumes those simulator commands take effect. No cabinet readback or safety validation was performed.
4. For a given trace and onset s, define H as times the healthy sample would yield a different **accepted** action. Define B as times at or after s when continuing the interruption would yield a different accepted action. Reject a healthy mismatch before s. Within a horizon of M candidate lengths, compute

   `lo = max({0} ∪ {t−s+1 for t in H})` and `hi = min({M} ∪ {t−s for t in B})`.

   Keep exactly the integer lengths satisfying lo ≤ L ≤ hi. An empty set gives no reuse. [Proof and cache model](PROTOCOL.md). This interval concerns equality to a chosen execution. Delay cost need not increase with L.
5. Fill the cases covered by this trace. Reset for the first remaining case. Stop only once all are covered. Share only physical traffic outcomes. The validation arm runs every window separately and checks both positive and negative membership decisions.

## What was measured

The predeclared [configuration](../../configs/outage_atlas.yaml) covers 8 onsets × 12 lengths × 2 fault types × 2 demand profiles × 3 seeds. Each arm adds six healthy references. Six additional local-only runs are separate. The [block table](evidence/report.md) and [full summary](evidence/summary.json) report the measured results. Each arm uses the same simulator, demand generator and signals. Delivery replay and inversion use different logic but share model assumptions. The second [standalone run](evidence/verified.json) recomputed all 1,152 estimates using only 26 representatives and matched the first run's stored direct traffic fingerprints and recomputed trip metrics. This is an implementation check on the same design.

- **Correctness.** All 5,018 representative-to-case comparisons agreed on class membership. Matches also agreed on recorded queues, connector counts, commanded signal states, accepted switches and parsed per-vehicle trip attributes. These checks do not compare every internal simulator state. All 2,411 validation and 77 standalone inventory entries passed their hash checks.
- **Cost.** Exhaustive simulation took 46.67 s versus 1.07 s for the grouped arm on this host, a 43.7× ratio in one timed census, including per-rollout file writes. These timers exclude shared setup, validation, final reporting, hashing and standalone checking. Interpreter startup, disk caching and output volume matter. The exact call count fell 97.75%. No general runtime multiplier has been established.
- **Incremental value.** The analytical baseline that reuses only the healthy trace needs 133 runs. Reusing changed traces separately within each onset and fault type needs 34. Sharing across starts and types saved another eight runs, to 26. These two baselines are counts derived from the exhaustive sequences. Neither was timed. Most absolute savings come from unchanged behaviour. A reviewer should compare against 34 as well as 1,158.
- **Mechanism.** Requests changed without a signal change in 247 windows. Accepted switches changed in 127. Relative waiting per departed vehicle increased in 99 windows, decreased in 28 and was unchanged in 1,025. These are counts on a designed grid, not estimated field probabilities.
- **Counterexample to monotone harm.** Balanced seed 62013, packet loss beginning at second 85, all 53 trips completed. One second gave zero change. Two through ten seconds added 0.0755 s/vehicle. Eleven and twelve seconds reduced waiting by 0.2547 s/vehicle. A binary search for a monotone harm threshold would be unsound here.
- **Adverse findings.** All 576 arterial windows left unfinished trips (62–64 arrivals of 81, all inserted). Even healthy pressure control completed only 63–64, while the local comparator completed 75–77. Local waiting was lower in all six healthy comparisons. The largest observed wait increase, 0.9074 s/vehicle, coincided with *more* arrivals than the healthy reference in that block. Interpret censored waiting jointly with completion. This study gives no grounds to recommend this controller for a city.

![Signed waiting effect by start, duration, seed and demand](evidence/waiting.png)

White denotes little or no change. Compare panels within a matched seed. All arterial panels are censored at 180 seconds.

## Decision and real-world scope

The predeclared engineering gate passed. Both profiles exhibited accepted changes, all comparisons matched, and grouped execution used fewer calls than healthy-only reuse and less elapsed time than exhaustive execution. Proceed to independent validation of the **audit method**. The result does not establish a highway benefit, the frequency of real faults, newness across all literature or publication readiness.

Potential users include signal laboratories screening a software update, operators scheduling hardware-in-the-loop tests and researchers choosing which communications traces to inspect. Measure utility in verified test cases per CPU-hour, missed service changes and time to produce an auditable outage report. A later agency study must calibrate traffic flows, timing plans, clock errors, link characteristics and controller fallback. No live signal interface is provided. If the application needs direct reductions in traffic delay today, this study offers no such intervention. The original research record remains separate.
