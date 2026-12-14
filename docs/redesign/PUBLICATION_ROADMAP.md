# Outage Atlas publication roadmap

**Decision, 14 December 2026.** Focus exclusively on Outage Atlas as an offline method for testing traffic signal controllers. The proposed contribution is a way to identify which interruption durations preserve executed decisions and to reuse simulations across matching cases. Publication prospects depend on differentiation from prior work, the usefulness of that result and the quality of the evidence. No acceptance probability is established.

**Planning estimate** — about three weeks to a draft decision and another two weeks for drafting and review if authorized. This is a proposed schedule. No additional experiment, paper draft or submission is authorized by this document.

## What a reviewer should be able to verify

|Question|Current evidence|Limit on interpretation|
|---|---|---|
|Can one simulation represent several interruption windows?|The [operating census](warm_v1/report.md) recovered 10,806 records with 13 runs per grouping method. A [hosted Linux rerun](REPRODUCTION_RESULT.md) matched the Windows case records and timing decisions.|All three grouping methods found the same classes. Reduced simulation count alone cannot distinguish the tree from shared-prefix replay.|
|When is the index useful?|At a 900-second duration cap the tree took about 6.85 ms against 133.93 ms for shared-prefix replay on the two healthy traces. See [cost and scope](WARM_FINDINGS.md).|The roughly 19.5-fold ratio covers compact matching, including index construction. The short-grid end-to-end timing target failed. No long impaired traffic trajectories were measured.|
|Do results transfer across controllers?|The [two-controller census](transfer_v1/report.md) recovered all 14,408 records. Two first decisions in one period accounted for all 166 changed cases.|The extension rule never acted. Its [15 eligible ticks](transfer_v1/eligibility.csv) could not cross the threshold for any nonnegative count. Multi-class recovery for this rule remains untested on these periods.|

## Week 1 — Establish the contribution

Completed for the current scope. [Prior-art review and search record](PRIOR_ART.md) · [Formal analysis and limits](FORMAL_ANALYSIS.md) · [Retrospective evidence](duration_check.json).

- [x] Update the [prior-art matrix](EVIDENCE.md) with a dated, reproducible search and citation follow-up. Cover timed pattern matching, inverse timing synthesis, transient fault pruning, checkpoint reuse and decision-equivalent simulation. Record the closest competing method and the precise overlap.
- [x] Put the [interval argument](PROTOCOL.md) and [indexed search](WARM_PROTOCOL.md) in one technical note. State the deterministic reset, single contiguous burst, newest-packet cache and controller-state assumptions. Distinguish action equivalence from equality of traffic metrics.
- [x] Derive the cost of preprocessing, compact queries, full table expansion and representative simulation separately. Identify the no-reuse worst case and a concrete failure outside the model, such as a rejected request that sets a hidden latch.

**Decision.** Write one defensible contribution statement with a source or test for each part. If existing work already supplies the same characterization, assess a reproducible benchmark or application paper. Avoid a priority claim.

**Outcome.** Pursue the single-burst duration characterization. One longest rollout identifies all within-group first differences under the stated assumptions. Generic representative selection and simulation reuse are established techniques. The targeted review does not establish priority.

## Week 2 — Resolve the main technical uncertainty

Completed under the [locked protocol](BOUNDARY_PROTOCOL.md). See the [findings and reproduction instructions](BOUNDARY_FINDINGS.md).

- [x] Construct a small deterministic SUMO fixture with an eligible green extension, a positive threshold and a populated cache. Include counts below, equal to and above the threshold. Test a granted extension, a prevented extension, phase lockout, loss, delay and recovery ties. Retain an inactive control.
- [x] Compare exhaustive packet delivery with shared-prefix replay, pilot Atlas and the tree. Check accepted timer changes, phase readback, first divergence, interval membership, traffic digests and class counts. Preserve any failing trace.
- [x] Stress the computational claim using a fixed set of onsets across duration caps, including low and high decision sensitivity. Compare identical outputs. Measure index construction, matching, memory and expanded reporting separately. The previous scaling study admitted fewer starts at longer caps. Keep its reported results unchanged.

**Decision.** Require zero discrepancies for every supported case. Investigate any mismatch before relying on the affected result. If the fixture is inactive, record that limit and omit a claim of changed-extension recovery. A designed fixture establishes mechanism coverage only. A speed win is not a prerequisite for reporting a correct method.

**Outcome.** All 516 cases and 2,304 pair predictions matched. Both extension directions occurred on the designed fixture. The tree passed the long-window compact criterion and cost more time than prefix replay at the shortest city cap. Proceed to the evidence audit.

## Week 3 — Audit the evidence and decide on Phase 12

Completed the [clean checkout review](CLEAN_REVIEW.md), [investigator packet](REVIEW_PACKET.md) and [venue assessment](VENUE_REVIEW.md). No outside investigator has reviewed the work yet.

- [x] Build a release candidate with an environment lock, benchmark retrieval and licensing notes, a short example, full audit commands and generated figures linked to their source records. Verify on a clean checkout. Preserve warnings and failed criteria in the release notes.
- [x] Prepare a review packet for another investigator. Include two small cases for manual checking, a trace that changes decisions and a counterexample outside the assumptions. Record whether independent review occurred. An automated rerun is a separate form of evidence.
- [x] Select a target venue by comparing scope and recent papers in simulation methods, intelligent transportation and software verification. Verify its current submission rules. Match each intended claim to a proof, result or explicit limitation.

**Stop rule.** After this bounded pass, recommend drafting if the contribution is distinct, the supported cases pass checks and the evidence can be regenerated. If a material correctness issue remains, isolate it. If only generality or speed is limited, narrow the claim and report the limitation. Avoid repeated campaigns aimed at obtaining a favorable result.

**Outcome.** Recommend a human-led methods draft for SIMULATION after explicit approval. The original and repeated long-cap criteria passed. Short-cap ordering varied and complete evaluation missed the runtime target. Literature priority and external validity remain open.

## Weeks 4–5 — Phase 12 in progress

- [x] Prepare an internal working draft on which single-link telemetry interruptions require a fresh simulation to recover the executed signal sequence.
- [x] Generate tables and 300 dpi figures from saved outputs covering duration classes, first decisions, matching and complete runtime, including inactive periods and adverse results.
- [x] Check reference metadata, rerun the archive verifier and record the [recovery-window discrepancy](PHASE12_EVIDENCE.md).
- [ ] Obtain human scientific review and revise the argument. Confirm authorship, rights, disclosures, venue and submission separately.

## Extensions outside the critical path

Independent traffic days, field communication logs and additional controller families would support broader operational claims. They are optional for a narrowly scoped methods paper. Do not infer expected outage harm, field safety or general runtime superiority from the current results.
