# Changelog

## [Unreleased]

- Started the Phase 12 author-review draft. Added reproducible tables,
  300 dpi figure export and checks of observed recovery time. Documented
  the mismatch between the original horizon and stated recovery minimum.

- Checked the candidate from a fresh GitHub clone. Preserved the repeat
  separately, tested agreement and recorded the short-cap timing reversal.
  Reviewed intended claims and venue requirements.

- Added an Outage Atlas review candidate with an isolated dependency lock,
  archived outputs, offline verification, generated figures and manual checks.

- Verified extension recovery and fixed-onset timing. Preserved the two
  run directories and logs in a small archive with a tested report rebuild.

- Specified extension boundary cases and fixed-onset matching measurements.
  Separated index construction from queries while retaining the bands interface.

- Documented the scope of the single-burst characterization, prior methods,
  complexity and failure examples. Added a longest-duration diagnostic and
  verified its predicted class boundaries against archived sequences.

- Added an Outage Atlas publication roadmap with a bounded validation plan,
  explicit evidence limits and a separate decision before Phase 12.

- Verified the transfer study against fresh exhaustive simulations and
  documented the inactive extension rule. Added timer and threshold checks,
  a compressed case table and a Windows-safe console summary.

- Reproduced the original operating census on hosted Ubuntu and preserved
  the GitHub checks and artifact provenance. The same timing decisions held.

- Added an opt-in single green extension and a separate transfer runner
  under the frozen design in `f330f9a`. Preserved the earlier cut rule.

- Audited the warmed receiver study from its saved packet and traffic
  observations. Added reproduction steps, generated case evidence, first
  decision diagnostics and prior-art comparisons. Preserved the missed
  end-to-end timing criterion and the longer-trace braking warnings.

- Implemented shared-prefix replay and a segment tree for first incompatible
  counts, plus paired comparisons against the previous interval code.

- Added a separate exhaustive reference runner for the warmed receiver
  study frozen in `8242941`. Retained the previous SUMO adapter and inputs.

- Verified all ten public pilot blocks, including the negative controls.
  Added a disk checker and generated evidence. Documented both failed
  criteria and the exploratory onset diagnostic. Phase 12 remains on hold.

- Froze the two-city pilot in `313aa15`. Added a checked public input loader,
  static-program adapter, indexed duration bounds and timed replay baselines.

### Outage Atlas research prototype

- Verified all 1,152 synthetic interruption windows against exhaustive SUMO.
  Recorded the standalone reproduction, measured costs, unfinished arterial
  demand, literature comparison, design choices and external validation plan.

- Added a standalone grouped mode and a cross-run checker that verifies
  stored hashes and trip metrics before generating the sensitivity map.

- Added a two-signal SUMO corridor, explicit delivery calendar and separate
  exhaustive and grouped runners with per-case trace and trip verification.

- Compared eight directions and specified a finite, independently checked
  burst study. Added an inverse duration calculation and feedback-loop tests.

### Phase 11 completion work

- Published the complete versioned research archive with per-file checksums;
  independently verified both public downloads and restored its actual source
  bundle. Closed Phase 11 technical prerequisites; Phase 12 remains unstarted.

- Completed and independently audited the frozen 45-checkpoint, 3645-training,
  1505-evaluation reserved-seed campaign with zero execution failures.
- Preserved 19 censored final evaluations and the action gate's zero incremental
  benefit over periodic pull. Generated seed-level tests, all-cell tables,
  diagnostics and five figures; no superiority or novelty claim.
- Added the complete readiness/disposition report and synchronized project
  status, experiment ledger and reproduction instructions. Phase 12 is unstarted.

- Added exclusive, checksummed research archives containing original records,
  all follow-up studies and restorable Git history. A restore/corruption test
  verifies the archive without modifying experimental data.

- Both finite metadata calibration settings passed every development
  completion cell; selected scale 0.1 using the predeclared rule.
- Froze the reserved-seed 45-checkpoint / 1505-evaluation campaign and
  captured runtime dependency versions before collection.

- Preserved the completion-termination study and predeclared a finite
  metadata-scale calibration, with explicit unsuccessful-selection handling.
- Added reusable read-only campaign verification of metrics, source,
  checkpoints, seed domains, pairing, schedules and communication counts.

- Completed the phase-relative development study; retained its failed
  usability outcome and predeclared a training-termination comparison.
- Added seed-level exact sign-flip statistics with Holm correction and
  documented close literature predecessors; no novelty claim is made.
- Added maximum message age and observed delivery-delay telemetry.

- Completed the frozen 9/27/81-episode study: 896 total SUMO episodes,
  no execution failures; the all-cell completion criterion failed.
- Added a versioned phase-relative encoder and matched development comparison
  to expose served/opposed demand and transition timing without replacing IQL.
- Added schema mismatch protection and neighbor-action influence diagnostics.

- Added a pinned optional SUMO in-process backend with a complete-trajectory
  equivalence test, preserving the existing default backend.
- Predeclared 9/27/81-episode training validation on new development seeds;
  frozen validation copies preserve the continuing training RNG stream.

### Follow-up v2 development evaluation

- Executed the predeclared pilot at `eada4cd`: 10 checkpoint sets, 40 training
  episodes and 50 frozen evaluations, with zero execution failures.
- Recorded unfavorable outcomes: every evaluation had unfinished trips;
  message suppression alone does not establish successful traffic control.
- Published the measured report and selected generated summary/manifest/
  integrity artifacts; retained full raw data separately and preserved all
  870 original Phase 11 files. Verified completed-run resume without changes.
- Deferred Phase 12 pending controlled training-budget validation and a
  separately frozen final evaluation; made no novelty or superiority claim.

### Follow-up v2 foundations

- Added a versioned train/evaluate/analyze runner with matched seeds and
  exploration, explicit held-out conditions, balanced robust exposure,
  new demand, immutable training logs/checkpoints, and paired seed analysis.
- Added frozen development-pilot and larger exploratory configurations; the
  pilot is defined before collection and is not a final research campaign.
- Used TraCI lane subscriptions for unchanged 50 ms state/queue sampling.

- Added receiver-local linear action-margin certificates, counted lossy/delayed
  request-response communication, and a matching periodic-pull control.
- Added time-resolved communication, minimum-green/yellow transitions,
  integrated queue rewards, and six communication feature configurations plus
  local-only mode in a separate follow-up environment.
- Fixed channel episode-reset counters/RNG and subsecond arithmetic boundaries.

- Added authoritative tripinfo-based per-vehicle waiting metrics with explicit
  unfinished/uninserted demand and completed-trip travel time.
- Added configuration/source/checkpoint-addressed campaign manifests and
  immutable retry attempts that count each successful logical run once.
- Made legacy audit read-only and blocked mutation of original Phase 11 paths.
- Recorded the user's authorized correction and action-sensitive IQL scope in
  `docs/FOLLOWUP_PROTOCOL.md` and the specification addendum.

### Fixed

- Communication-aware environment step telemetry now snapshots channel
  counters after its send/receive round, matching scheduler and cache timing.
  Three regression cases cover immediate delivery, delay, and complete loss.
  Original Phase 11 outputs and checkpoints were preserved.

### Audited

- Independently verified the 755-record design, all 15 production checkpoint
  hashes, 151 summaries, and six stored comparisons. Recorded metric,
  timing, provenance, baseline, and statistical limitations in
  `docs/PHASE11_AUDIT.md`; Phase 12 remains unstarted.
- Validated five original replays and five separately stored corrected
  replays; all 870 original artifact file hashes remained unchanged.

### Added

- Phase 0 Python project configuration and package scaffold.
- Phase 1 deterministic SUMO grid, routes, configuration, and TraCI wrapper.
- Traffic-state extraction, signal control, metrics, integration tests, and
  smoke-test tooling.
- Phase 2 single-agent RL environment, NumPy-only linear Q-learning baseline,
  model persistence, smoke training, and evaluation logging.
- Phase 3 synchronized four-agent Independent Q-Learning baseline with local
  observations/rewards, independent checkpoints, and evaluation logging.
- Phase 4 ideal communication channel with typed messages, explicit 2x2
  neighbors, deterministic zero-delay delivery, and Phase 3 integration hooks.
- Phase 5 configurable seeded packet loss with delivery/drop telemetry and
  zero-delay-only validation.
- Phase 6 deterministic fixed communication delay driven by simulation
  timestamps, pending-message queues, and delay telemetry.
- Phase 7 configurable combined packet-loss/delay matrix, frozen-checkpoint
  runner, raw run storage, and summary aggregation.
- Phase 8 separate freshness-aware communication policy, latest-neighbor cache,
  simulation-time age decay, 23-feature observations, and checkpoint metadata.
- Phase 9 condition-randomized robust-training pipeline with balanced-cycle
  scheduling, isolated seed streams, episode metrics, and separate checkpoint
  metadata.
- Phase 10 deterministic always/periodic/adaptive transmission scheduler with
  heartbeat, trigger, suppression, and communication-reduction telemetry.
- Phase 11 reproducible final-evaluation runner, frozen checkpoint audit,
  resumable raw results, statistical summaries, paired comparisons, and plots.
- Phase 11 campaign completed 755/755 required evaluation episodes without
  failures; measured outcomes are documented without superiority claims.
