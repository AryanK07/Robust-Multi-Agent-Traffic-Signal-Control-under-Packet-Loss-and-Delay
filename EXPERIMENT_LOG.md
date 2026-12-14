# Experiment Log

## Phase 12 descriptive recovery audit — 2026-12-14

Retrospective analysis of the operating and transfer case files at
`aa99af3`. No new SUMO runs, exclusions, tuning or changes to original
campaigns. Follow-up after the burst ranged from 1 to 99 controlled
ticks. Of 540 operating and 720 transfer windows with fewer than ten
recovery ticks, none changed the observed intervention history.
See [exhibit provenance and scope](docs/redesign/PHASE12_EVIDENCE.md).

## Outage Atlas rc1_physical and rc1_fixed — 2026-12-14

Fresh GitHub clone at `5ae7aadc7c6a9b98ab19baafe7bb248d752ce00d`.
Same [configuration](configs/atlas_boundary.yaml) and [protocol](docs/redesign/BOUNDARY_PROTOCOL.md)
as boundary_001 and fixed_001. No training. Two-junction SUMO crossing,
32 ticks, four profiles, loss and four-tick delay, seeds 97501 and 97502.
Fixed healthy traces and analytical workloads, order seed 97503.
All 516 case records and 2,304 duration comparisons matched. The 576
trials repeated the long compact criterion. The ordering reversed for
Cologne at ten ticks. Same host and workload, no additional traffic days.
See the [repeat and archive](docs/redesign/CLEAN_REVIEW.md).

## Outage Atlas boundary_001 and fixed_001 — 2026-12-14

Runner `873dd688ce0999b9236942cdaf7a2d32ed20b7bc` ·
[Protocol](docs/redesign/BOUNDARY_PROTOCOL.md) · [Configuration](configs/atlas_boundary.yaml) ·
[Results and limitations](docs/redesign/BOUNDARY_FINDINGS.md).

- No training. Two SUMO junctions, 32 ticks, four engineered profiles,
  seed 97501, shuffled grouping order 97502. Six priming ticks followed
  by eight possible onsets with lengths 1–8, loss or four-second delay.
  All three methods recovered all 516 records in seven resets each.
  Of 512 impaired windows, 150 changed a decision at one designed deadline.
  All 2,304 duration pair predictions matched.
- Matching on archived city frames (94104) and two constructed workloads,
  order seed 97503. All 576 trials matched direct checks. The 900-tick
  compact criterion passed. Both cities favored prefix replay at ten ticks.
  No long impaired city runs or end-to-end speed conclusion.
- The [archive](docs/redesign/boundary_v1/evidence.zip) retains the original
  manifests, input files, measurements and logs, including an optional
  PyArrow compatibility warning. All published outputs regenerated exactly.

## Retrospective duration comparison — 2026-12-14

No new simulation. The [checker](scripts/check_duration.py) reads
`warm_ref_001` at `0288787` and `transfer_001` at `0697814` using the original
configurations, periods and seeds. Each fixed block, start and mode uses the
ten-tick rollout to predict where lengths zero through ten differ. The
[audit record](docs/redesign/duration_check.json) includes source inventory
digests and all nonempty cut lists. All 138,600 first-difference comparisons
matched, including 2,136 pairs with different actions. Only 85 of 2,520
groups were nonconstant. Overlapping comparisons are dependent. This
post hoc check does not change the original campaign criteria or timings.
See [interpretation and commands](docs/redesign/FORMAL_ANALYSIS.md).

## Two-controller transfer study transfer_001 — 2026-12-14

[Protocol](docs/redesign/TRANSFER_PROTOCOL.md) `f330f9a`, simulation commit
`0697814`, `configs/atlas_transfer.yaml`. RESCO Cologne3 and Ingolstadt7
at offsets 600 and 1200 s, paired seeds 96101 and 96102. Green shortening
and one-time green extension, no learning. Native warm-up 90 s, 30 healthy
ticks, 90 starts, lengths 1–10 and loss or four additional seconds of delay.
14,400 interruptions plus eight healthy references. Exact recovery passed.
The sensitivity criterion failed. All 166 changed windows arose from two
decisions in one shortening block. No extensions occurred. [Results, warnings,
post hoc diagnosis and console correction](docs/redesign/TRANSFER_FINDINGS.md).
Raw records under `results/outage_atlas/transfer_001`.

## Cross-machine operating study reproduction — 2026-12-14

Hosted Ubuntu 24.04, Python 3.12, SUMO 1.27.1. Workflow `9805ef8` at
`codex/warm-replication` checked out `5da0b05` and used the original
operating design, seeds, networks and cases. Full census, grouped
assessment and scaling repeated. All three case and effect tables matched
the Windows checkout and both timing decisions repeated. The
[job record](docs/redesign/REPRODUCTION_RESULT.md) documents the
scope and evidence retention. Automated reproduction only.

## Operating interruption study warm_001 — 2026-12-14

Protocol `8242941`, reference `0288787`, grouped and scaling arms `84db114`.
[Design](docs/redesign/WARM_PROTOCOL.md), `configs/atlas_warm.yaml` and pinned
RESCO inputs from `configs/atlas_external.yaml`. Cologne3 and Ingolstadt7 at
offsets 300, 900 and 1500 s, seeds 94101–94103. No training. Native warm-up
90 s and 30 healthy receiver ticks. Every onset from 30 through 119, lengths
1–10, loss and four additional seconds of delay. Three sequential randomized
repetitions per grouped arm. Seed 94104 at offset 1800 for separate healthy
scaling traces with nine timing rounds. See [generated tables](docs/redesign/warm_v1/report.md).
All 10,800 impaired cases matched, including traffic metrics. Sensitivity and
compact matching passed. Full runtime failed. Three distinct first-decision
points explain all changed windows in the post hoc check. Shared demand,
active vehicles at cutoff, signal conflict warning and two braking events on
the longer trace limit interpretation. [Audit and archive](docs/redesign/WARM_FINDINGS.md).
Raw records in `results/outage_atlas/warm_{ref,grouped,scaling}_001`.

## Public-network pilot public_001 — 2026-12-14

[Protocol](docs/redesign/EXTERNAL_PROTOCOL.md) 313aa15, runner 4bef4dd,
`configs/atlas_external.yaml`. RESCO Cologne3 and Ingolstadt7, seeds
83101–83103, one deterministic green-shortening receiver, local and
fixed controls on 83101. No training. Six starts, ten lengths, loss
or four seconds of delay. Warm-up 60 s, observation 140 s. The
[generated report](docs/redesign/public_v1/report.md) records timings,
classes and local stopped-vehicle exposure. All 1,200 windows matched
exhaustive runs, including controls. The two research criteria failed.
Changed actions were confined to startup in Cologne. A separate
[post hoc diagnostic](docs/redesign/PUBLIC_FINDINGS.md) uses the same
healthy traces. No new measured traffic outcomes were inferred from it.
Raw JSON in `results/outage_atlas/public_001`, log alongside it.
Background signal warning and truncation documented. No collision or
teleport stop. No changes to the original Phase 11 campaign.

## Outage Atlas development and standalone check — 2026-12-14

Protocol 10b8a17, configuration `configs/outage_atlas.yaml`, exhaustive and
grouped census a11714e in `results/outage_atlas/development_001`, standalone
check 7a3f784 in `results/outage_atlas/fast_001`. Two synthetic crossings,
three paired seeds 62011–62013, two profiles, 180 seconds, 8 onsets, 12
durations and loss or four-second added delay. Deterministic queue controllers,
no training. 1,152 impaired cases plus six matched references per arm, six
additional local runs. 26 grouped vs 1,158 direct physical runs, 46.67 s
direct vs 1.07 s grouped in the timed portion. All 5,018 membership checks
passed. Another 26 standalone runs recovered all 1,152 cases. Zero unfinished
balanced cases and 576 unfinished arterial cases. 99 waiting increases,
28 decreases and 1,025 unchanged. See the [analysis](docs/redesign/README.md)
for timing exclusions, assumptions and adverse findings. Development census
only. All raw records retained separately from Phase 11.

## Archive verification — 2026-11-14

The original campaign, audit and all seven follow-up campaign directories were
archived without raw-data edits. The 47,861,822-byte ZIP contains 36,412 verified
payload files and a per-file manifest. GitHub digests and both public downloads
match local checksums; actual Git-bundle restoration recovered all recorded
source commits. See [archive evidence](docs/RESEARCH_ARCHIVE.md). An initial
post-publication HTTP 404 resolved on a read-only download retry; assets were
not replaced. This is archival verification, not another traffic experiment.

## Reserved-seed final campaign — 2026-11-13

- ID `reserved_final_001`, source `c9547d6176e4d15520ea9492e6a5088879dfa6fd`,
  configuration `configs/phase11_reserved_final.yaml`; protocol and analysis
  committed before collection. Reserved master seeds 41001–41005.
- Existing four-junction network; 20 seeded vehicles over 30 seconds,
  120-second evaluation; 50 ms simulation / 100 ms communication / 1 s actions.
- Nine variants, matched 81 training episodes, alpha 0.01, gamma 0.95, epsilon
  0.2 training / 0 evaluation; phase-relative state, metadata scale 0.1 and
  training termination after all active/future demand clears. Robust training
  uses nine complete cycles of losses 0/0.1/0.2 × delays 0/250/500 ms.
- Evaluation: all 25 declared conditions, nine extreme held-outs, five full
  robust communication strategies on identical frozen checkpoints.
- Completed 45 checkpoint sets, 3645 training and 1505 evaluation episodes;
  zero execution failures. Nineteen evaluations were censored, all full ideal
  seed 41003. All training traffic completed. No test-outcome retuning.
- Independent audit verified exact coverage, 180 checkpoint files, 73 source
  files, recomputed tripinfo metrics, paired demand, seed separation, training
  schedules and transmission accounting. Original 870 files are unchanged.
- Mean waiting: full ideal 9.84272 s/vehicle, full robust/local 6.9195.
  Completion: full ideal 96.6%, full robust/local 100%. Held-out robust-minus-
  ideal effect -2.3343 s, descriptive 95% interval [-8.5167,3.8482].
- Full robust mean attempts: always 9600, periodic 960, state-change 339.6,
  periodic pull and action-sensitive both 1793.92. All 600000 action-bound
  checks were uncertain; no gate-specific suppression benefit was observed.
- All 13 Holm-adjusted p-values equal 1; five seeds cannot support a p<0.05
  exact two-sided rejection. No superiority, equivalence or novelty claim.
- Full robust matched local on all seven compared traffic fields across all
  625 strategy/condition/seed records. Neighbor-zeroing changed 732/60000
  immediate full-robust always actions; this diagnostic is not a trained
  ablation or evidence of useful coordination.
- Generated statistics, seed-level effects, all condition summaries,
  degradation values and five figures are linked from
  [the Phase 11 readiness report](docs/PHASE11_READINESS.md). The small scenario,
  fixed delays, one traffic stream per seed, censoring and empty-network
  communication tail remain limitations. Phase 12 is unstarted.

## Finite metadata calibration — 2026-11-13

- IDs `metadata_calibration_01` and `metadata_calibration_001`, source
  `57d2b94`, scales 0.1 and 0.01 respectively. Seeds 31001/31002; two full
  variants; unchanged phase-relative/termination settings and 81 episodes.
- Each setting completed 324 training, 24 validation and 12 exploratory
  evaluation episodes without execution failure. Both completed 100% of
  trips in all eight episode-81 validation cells. Both settings are retained.
- The predeclared largest-passing-scale rule selects 0.1. No reserved seed
  informed this selection. The final configuration and analysis are frozen
  in `docs/PHASE11_RESERVED_PROTOCOL.md` before collection.

## Completion-terminated training validation — 2026-11-13

- ID `training_validation_004`, source `ac0cf6f`, configuration
  `configs/training_validation_v4.yaml`; same development seeds and budgets.
- Completed 810 training, 60 validation, 26 exploratory evaluation episodes;
  zero execution failures. Local/plain variants reached the episode-81
  validation criterion; full variants did not. All outcomes are retained.
- A finite two-setting metadata calibration is predeclared separately in
  `docs/METADATA_CALIBRATION_PROTOCOL.md`; no reserved test seeds were used.

## Phase-relative training validation — 2026-11-13

- ID `training_validation_003`, source `094b1f1`, configuration
  `configs/training_validation_v3.yaml`; same development seeds, budgets,
  reward, demand and evaluation cells as `training_validation_001`.
- Completed 810 training, 60 validation and 26 exploratory evaluation
  episodes; zero execution failures. Local validation completed all trips
  at 81 episodes, but the full-model failures kept the all-cell 95% criterion
  unmet. All observations are preserved; no final test streams were used.
- Mean last training arrival: 86.7115 seconds, leaving 33.2885 seconds of
  empty-network updates. A separate controlled termination study is defined
  in `docs/TRAFFIC_TERMINATION_VALIDATION.md` before collecting it.

## Aggregate-observation training validation — 2026-11-13

- ID `training_validation_001`, source `b3a2766`, configuration
  `configs/training_validation_v1.yaml`, seeds 31001/31002.
- Five variants, 81 training episodes each, frozen checks at 9/27/81 with
  separate validation streams; unchanged v2 settings and original network.
- Completed 810 training, 60 validation and 26 exploratory evaluation
  episodes with zero execution failures. The 95%-completion-in-every-cell
  criterion failed. No seeds/checkpoints were removed or budget extended.
- [Complete checkpoint table](docs/TRAINING_VALIDATION_RESULTS.md).
  A separate matched phase-relative feature comparison is predeclared in
  `docs/PHASE_RELATIVE_VALIDATION.md`; original and v2 data are preserved.

## Follow-up v2 development pilot — 2026-11-13

- Experiment ID: `followup_v2/development_001`; source commit
  `eada4cdc26ac7ca07791b4e48e1f1d7ab2ad3209`.
- Configuration: `configs/followup_v2.yaml`, resolved pilot overrides;
  master seeds 20261/20262, separate train/evaluation streams, original four
  junctions, 20 seeded departures over 30 seconds, 120-second episodes.
- Training: five variants, four episodes each, learning rate 0.01, discount
  0.95, epsilon 0.2. Robust exposure is a seeded incomplete nine-condition
  cycle over losses 0/0.1/0.2 and delays 0/250/500 ms.
- Evaluation: frozen weights, epsilon zero, matched demand; conditions
  (0,0), (0.1,250 ms), held-out (0.3,1000 ms). Five strategies reuse the full
  robust checkpoint. Ten checkpoint sets, 40 training episodes and 50
  evaluations completed with no execution failures.
- Metrics: tripinfo accumulated per-vehicle waiting to horizon, completion,
  unfinished/uninserted demand, travel, queue, reward and communication cost.
- All training episodes completed 20/20 trips; all frozen evaluations were
  censored. Full ideal/robust waiting means were 47.7575/61.1775 seconds and
  completion fractions 50%/37.5%. These are development observations, not
  comparable to the original waiting proxy or proof of a general ranking.
- Full robust communication attempts averaged 9600 always, 960 periodic,
  206 state-change adaptive, 1797.67 periodic pull, and 564.67 action-sensitive.
  Traffic metrics matched across strategies within each seed-condition;
  the action-sensitive method did not dominate the simpler adaptive control.
- Limitations: two independent master seeds, four training episodes,
  incomplete robust exposure, censored traffic outcomes, three evaluation
  cells and no collected component-ablation campaign. No convergence,
  equivalence, superiority or novelty claim. Parameters were not retuned.
- Validation: 93 tests passed and compilation passed; 90 tripinfo records,
  40 checkpoint hashes, exact evaluation coverage, seed pairing, source
  identity and counter consistency verified. Resume preserved all 421
  campaign manifest/raw/artifact files; original 870 files remain unchanged.
- Full results, paired uncertainty, selected generated artifacts and ranked
  next actions: [development report](docs/FOLLOWUP_DEVELOPMENT_RESULTS.md).
  Raw data remain local in `results/followup_v2/development_001/`.

## Historical development log

Earlier entries below retain the history of individual development phases.
The original Phase 11 campaign is preserved locally; its independent audit is
documented in `docs/PHASE11_AUDIT.md`. Historical statements about unstarted
phases are not the current status.

The Phase 3 smoke-training run is functional verification only, not a research
experiment. It uses seed 42, two training episodes, one evaluation episode,
agents A0/A1/B0/B1, and ideal communication conditions (0% packet loss, 0 ms
delay). Its machine-readable outputs are ignored under `results/phase3/`.

The Phase 4 communication smoke test is functional verification only, not a
research experiment. It verifies an A0-to-A1 message at simulation time 10.0,
including payload, generation timestamp, and immediate delivery timestamp.

The Phase 5 packet-loss smoke test is functional verification only, not a
research experiment. It checks deterministic 0% delivery and reproducibility
of an intermediate seeded packet-loss sequence. No traffic-performance or
robustness conclusion is drawn.

The Phase 6 communication-delay smoke test is functional verification only, not
a research experiment. It checks an A0-to-A1 message generated at simulation
time 10.0 with a fixed 250 ms delay, including unavailable-before-boundary,
exact-boundary delivery, timestamp preservation, telemetry, and compatibility
with complete packet loss. No traffic-performance or robustness conclusion is
drawn. Combined packet-loss and delay evaluation remains Phase 7 work.

Phase 7 framework status: no full research matrix has been run. The configured
matrix contains 25 conditions and five replicate seeds. The runner preserves
run-level JSON results and aggregates successful numeric metrics without
replacing failures. The Phase 7 smoke script exercises four representative
conditions as functional verification only. A causal-path audit found that
Phase 3 policies use local observations only; no communicated messages are
currently generated or consumed by action selection, so no traffic-performance
degradation is claimed from packet loss or delay. Robustness and
message-age-aware policy inputs remain Phase 8 work.

A bounded one-condition frozen-checkpoint pilot was executed for 10% loss and
250 ms delay using seed 42. It is functional framework validation, not a final
benchmark or research conclusion; its raw output is kept under the ignored
Phase 7 results directory.

Phase 8 status: a separate freshness-aware communication policy now consumes
neighbor traffic snapshots. Its 23-feature observation includes availability,
simulation-time age, exponential freshness, stale status, and freshness-weighted
neighbor features. The original five-feature Phase 3 policy and checkpoints are
preserved. The Phase 8 smoke test is functional verification only; no robust
training, superiority claim, or final performance experiment has been run.

Phase 9 status: the robust-training framework uses the Phase 7 25-condition
matrix with a balanced shuffled-cycle schedule. The ideal-trained
communication-aware baseline is restricted to 0% loss and 0 ms delay; the
robust-trained policy uses the impairment distribution and remains a separate
fresh initialization. SeedSequence-derived episode streams separate learner,
condition-schedule, packet-loss, and SUMO randomness. A two-episode-per-variant
smoke run with master seed 42 completed as functional software verification
only. No production robust training, convergence claim, superiority claim, or
statistical evaluation has been performed. Phase 10 adaptive communication
has not started.

Phase 10 status: deterministic rule-based always, periodic, and adaptive
event-triggered transmission scheduling is implemented separately from the
policy, channel, and freshness cache. The scheduler compares normalized
five-feature snapshots against the last transmission attempt and uses a
simulation-time heartbeat. Acknowledgements are not available, so attempted
transmissions update scheduler reference state even if packet loss drops them.
The Phase 10 smoke test is functional verification only; no communication
efficiency or traffic-performance conclusion has been drawn. Phase 11 and
Phase 12 have not started.

Phase 11 final evaluation:

- Design: 2 communication-aware policies x 3 strategies x 25 Phase 7
  conditions x 5 master seeds, plus 5 local-only reference episodes.
- Training: fresh frozen checkpoints, 25 episodes per seed and policy; ideal
  communication-aware training used 0% loss/0 ms delay, robust training used
  one balanced 25-condition cycle, and local-only training disabled
  communication.
- Evaluation: deterministic actions, matched traffic-demand seeds, separate
  packet-loss streams, fixed 20-step episodes, and no policy updates.
- Coverage: 755 required, 755 successful, 0 failed, 0 pending.
- Primary metric: average vehicle waiting time. Secondary metrics include
  total waiting, queue lengths, completed trips, reward, send attempts,
  delivery/drop telemetry, message age, stale proportion, pending messages,
  scheduler opportunities, suppression, and reduction.
- Statistical method: descriptive mean, standard deviation, median, and
  95% normal-approximation intervals. Paired comparisons aggregate across
  conditions per frozen master-seed checkpoint; five seeds limit inference.
- Measured outcome: ideal-trained communication-aware mean waiting time was
  0.0942 s across conditions and strategies; robust-trained was 0.1530 s.
  Periodic and adaptive each made 160 sends per episode with zero suppression
  and zero communication reduction under the frozen 1000 ms settings, so
  their traffic metrics matched always transmission in this campaign.
- Interpretation: the result is mixed and specific to the small deterministic
  SUMO scenario and 25-episode training budget. It does not establish
  robustness superiority or adaptive communication benefit.
- Raw records and generated analysis are preserved locally under
  `results/phase11/` and are ignored by Git. Phase 12 has not started.

Phase 11 independent audit — 2026-11-12:

- Audit ID: `phase11_audit_v1`; source at inspection:
  `4161f42c13e0a1c89f8ce307579befcbbb530378`.
- Original records all name `9b8b212d482e447583ef6df7daa9467a2b6e478c`, which
  predates the Phase 11 runner. This provenance gap is recorded, not repaired
  by rewriting historical metadata.
- Read-only analysis verified all 755 required records, 15 production
  checkpoint sets, 25 training records per set, 151 summaries, and six stored
  comparisons. Recomputed original waiting-field means: ideal 0.0942471910,
  robust 0.1530476904. This field is not accumulated waiting per vehicle.
- Five original frozen evaluations reproduced all fields except the expected
  current Git hash. Five diagnostic traces checked message influence, policy
  immutability, metric semantics, and channel-counter timing. A separate
  reset diagnostic found channel counters persist across environment resets;
  the original campaign creates fresh environments and is unaffected by that
  lifecycle issue.
- Corrected only the post-step channel telemetry snapshot. Three new tests
  failed before the correction and passed afterward. Full suite: 68 passed.
- Five corrected replays are isolated in
  `results/phase11_audit_v1/corrected_replays/`, each with original run ID,
  source-file SHA-256, timestamp, and modified-working-tree provenance.
  Communication-aware send counts changed from 160 to 168; all traffic
  outputs and scheduler reductions matched. The local-only control was
  unchanged. No checkpoint was retrained.
- Configurations, selected seeds/conditions, detailed trace measurements,
  differences, and all 870 original artifact hashes are recorded in the
  audit directory. SUMO emitted emergency-braking/red-light-stop warnings
  during some replays; those episodes completed, but the warnings reinforce
  the signal-transition limitation documented in the audit.
- This was bounded software validation, not a new final campaign or a
  successful robustness experiment. Original artifacts remain byte-identical.
  Follow-up protocol changes require review; Phase 12 has not started.
