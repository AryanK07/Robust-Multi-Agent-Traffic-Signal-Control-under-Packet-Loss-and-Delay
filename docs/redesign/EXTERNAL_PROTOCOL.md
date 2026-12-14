# Public-network pilot v1, 14 December 2026

Frozen before collecting any interruption results on either public network. This is an external geometry and cost pilot for the [offline redesign](PROTOCOL.md). It does not replace the Phase 11 record or test learned controllers. No significance, field safety or publication claim.

## Inputs and scope

Use the [RESCO environments at the pinned revision](https://github.com/Pi-Star-Lab/RESCO/tree/f1ed9a174f8de41fc9d8689373b836bc882570dc/resco_benchmark/environments) by Ault and Sharon, with [configuration and SHA-256 values](../../configs/atlas_external.yaml). Use the original configuration, network and demand files locally. Retain the upstream license files (Cologne3 CC BY-NC-SA 3.0, Ingolstadt7 GPL v3). No redistribution of these inputs here. Only these subsets and time prefixes are tested, outside the RESCO leaderboard protocol.

These are two modest multi-signal city networks with different phase plans. Select the lexicographically first light in each, leaving all others on their native programs. Before freezing, seed 12001 was used for unmodified startup, timing and phase timer API checks. SUMO 1.27.1 warns of two conflicting green links on a background Ingolstadt program (phase 4, cluster beginning 371462086). Preserve and report warnings. Stop on detected collision, teleport, inconsistent readback or discrepancy. Retain failures. Do not change geometry or silently drop blocks.

Three new SUMO seeds per network vary microscopic behaviour on the same routes/trip definitions. These are not independent days. Start at the supplied begin, run 60 s of native warm-up and 140 s of observation without drain. Include active vehicles. No extrapolation to the entire hour. Reset the receiver at observation start. Enumerate all 120 windows per block, with six uniformly spaced onsets, lengths 1 through 10, loss or four seconds of added delay, plus healthy. Use the [original transport contract](PROTOCOL.md). No parameter selection from the outcomes.

## Receiver and checks

Each second sum vehicles on unique outgoing lanes of controlled connections into one timestamped message. Count halted vehicles on unique incoming lanes, assigning lanes with any G/g to served, the rest to opposed. Mixed-turn lanes are approximations. After five seconds of green, with no yellow, at least one opposing vehicle stopped and more than one second remaining, shorten remaining green to one second if twice (served minus opposed queue) is strictly below the received count. This illustrative deterministic rule preserves phase order and yellow. Verify the timer write, subsequent phase progression and all lights' phase traces. The accepted action is a timer change. No request buffering. Use local-only (sample always zero) and fixed native timing (ineligible) as negative controls on the first seed of each network. Both must yield one class each.

Primary correctness requires equality to fresh exhaustive runs for every accepted-action sequence, observed signal and lane trace digest, and traffic summary. Check all interval memberships including missing matches against exhaustive actions. Require a bijection of full Atlas representatives and exhaustive action classes. Report changed cases and paired differences in the integral of stopped incoming vehicles over observed seconds. Count network arrivals and departures, active vehicles and pending insertion at cutoff. This is censored queue exposure, not trip waiting or an estimate of outage probabilities.

## Comparisons and decision

Within each block independently time five arms in seeded shuffled order. All start with healthy, then take the first uncovered window in start, length, delay order. No shared simulations. All return the same expanded in-memory case table.

1. Exhaustive SUMO.
2. Eliminate only matches to the nominal trace, then run every remaining case.
3. Also reuse changed traces within their own onset and mode.
4. Cross-onset replay. On each representative, precompute first and last mismatch with healthy inputs. Reject cases missing either mismatch, otherwise replay the affected samples individually until the first disagreement. This exact comparator can equal Atlas in run count.
5. Cross-onset interval inversion. Use the same mismatch index but intersect duration constraints once per onset and mode, stopping on first continuing mismatch. Compare bounds to the original implementation outside timing.

Repeat arms 4 and 5 in two further shuffled pairs on sensitive blocks. Use within-block median wall times then report per-network and pooled sums, plus CPU time and raw repeats. Include simulation startup, reset, readback, matching and expansion. Exclude imports, downloads, serialization and post-run checks. Same sequential process. Controls are separate. Secondary diagnostic on the healthy trace of each sensitive block compares matching alone for all onsets admitting 60 ticks, both modes and all lengths 1–60, five shuffled paired measurements with identical expanded membership. Check equality. This is computational scaling only, without fresh physical validation on that larger grid.

A useful pilot needs zero discrepancies, changed behaviour in both cities, and fewer sensitive-block simulations than nominal-only. Require at least 10% lower pooled wall time than the fastest other exact arm and lower time in each city to motivate a runtime advantage study. A matching-only gain cannot satisfy this criterion. This engineering threshold is provisional. If it fails, limit claims to correctness, costs and compact characterization. No inference from nested windows, timing repeats or the small number of seeds. Retain all outcomes and require separate replication before generalizing.

## Reproduction

Protocol commit `313aa15`. From the repository root with the [research environment](REPRODUCTION.md), use an unused output name and capture stderr in a fresh file. The first command retrieves missing benchmark files, without replacing existing files. Both commands verify hashes. Expect repeated native SUMO warnings for Ingolstadt.

```powershell
python scripts/run_external.py --fetch
python scripts/run_external.py --output results/outage_atlas/public_001 2> results/outage_atlas/public_001.stderr.log
```

Each block stores ordered runs with frame inputs, actual action sequences, outcome digests, owners, intervals for the pending cases, CPU and wall time. The independent census also checks full-length bands for every representative. Warnings are outside the JSON inventory. Use a new folder and log on replication. Hashes detect accidental changes to the recorded files. They do not authenticate the author.
