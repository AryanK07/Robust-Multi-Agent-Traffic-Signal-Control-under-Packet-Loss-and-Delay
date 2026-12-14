# Outage Atlas prior-art review and claim boundaries

**Review date:** 14 December 2026. [Existing evidence matrix](EVIDENCE.md) · [Technical note and tests](FORMAL_ANALYSIS.md) · [Publication roadmap](PUBLICATION_ROADMAP.md)

## Decision

The closest precedent for the **outer algorithm** is André and Fribourg's [behavioral cartography](https://doi.org/10.1007/978-3-642-15349-5_5). Their Algorithm 2 checks which parameter points remain uncovered, runs an inverse procedure at such a point and adds the region it covers. The closest precedent for **generalizing from a simulated trajectory** is [Alur and colleagues](https://www.cis.upenn.edu/~alur/Emsoft08GM.pdf). Their work infers equivalent initial states from a discrete simulation. Both precedents materially narrow what this project can claim.

**Candidate contribution for technical review.** Under a single contiguous interruption with newest-generation delivery, immediate recovery and deterministic action-mediated feedback, Outage Atlas gives an exact integer interval for durations matching a recorded intervention sequence. At a fixed onset and mode, comparisons on the longest rollout also identify every duration boundary and the first divergent tick for any pair. A threshold-specific index answers compact matching queries. The [archive check](duration_check.json) tests the boundary calculation against stored exhaustive interventions. The [operating study](WARM_FINDINGS.md) separately measures compact matching and total cost.

The evidence supports presenting this as a restricted characterization and implementation. Representative selection, equivalence classes, earlier stopping, segment trees, and the general idea of avoiding repeated simulations all have precedents. The targeted search did not establish literature priority for the duration result. A reviewer could regard it as a direct specialization of existing inverse methods or a simple consequence of immediate recovery. Its value depends on transparent assumptions, usable certificates and fair cost measurements.

## Closest-method comparison

|Work and source passage|Shared ground|Specific distinction to defend|
|---|---|---|
|André, Chatain, Fribourg and Encrenaz, [inverse method](https://lsv.ens-paris-saclay.fr/Publis/PAPERS/PDF/ACEF-rp08.pdf), abstract and introduction|Use reference parameter values to constrain changes that preserve behavior.|A time-abstract equivalence guarantee on automata differs from equality of accepted timer interventions at every sampled tick. Our dependence on fresh recovery permits direct lower and upper integer bounds.|
|André and Fribourg, [Behavioral Cartography of Timed Automata](https://lsv.ens-paris-saclay.fr/Publis/PAPERS/PDF/AF-rp10.pdf), Definition 5 and §4.2, Algorithm 2|Partition a bounded parameter search through behavior-preserving regions around uncovered points.|Our horizontal slices fix onset and mode, and vary only length. An individual reference gives the entire matching slice. A longest trace gives every cut within that slice. We make no convexity claim over the joint onset, mode and duration space.|
|Alur, Kanade, Ramesh and Shashidhar, [symbolic simulation coverage](https://www.cis.upenn.edu/~alur/Emsoft08GM.pdf), abstract and introduction|Infer inputs that preserve discrete locations at each step, avoiding redundant simulation.|Their equivalence concerns initial states. Our initial conditions are paired. The variable is a packet-delivery schedule, and the result depends on fresh packets eliminating channel history after recovery.|
|Waga, André and Hasuo, [Parametric Timed Pattern Matching](https://arxiv.org/pdf/1903.07328), introduction and §§3–4|Compute time ranges and parameter values for a specification on a log. Skipping already has precedents.|An altered intervention can change subsequent traffic and sender counts. A trace comparison can certify agreement or first divergence, but a different action class still needs its own traffic outcome. No benchmark against their implementation has been run.|
|Pusz, Dietrich and Lohmann, [data-flow fault pruning](https://www.sra.uni-hannover.de/Publications/2021/pusz_21_lctes.pdf), abstract and introduction|Group transient faults by guaranteed equivalence and execute representative injections.|Their analysis tracks instruction effects and masking in hardware. Our equivalence object is an accepted signal sequence. The specific question is where contiguous packet durations split, including among non-healthy cases.|
|Mancini and colleagues, [Simulator Semantics for System Level Formal Verification](https://iris.uniroma1.it/retrieve/e3835316-e85c-15e8-e053-a505fe0a3de9/Mancini_Simulator_2015.pdf), introduction and §3|Avoid repeating shared disturbance prefixes through simulator save and restore.|A distinct class here starts from reset. A checkpoint method may reduce work even when every case changes a decision. Counts of runs alone cannot compare the costs.|
|Dai and colleagues, [trajectory reuse for finite state machines](https://www.mdpi.com/2076-3417/16/21/11047), abstract and introduction|Check whether changed guards preserve decision selections, and reuse trajectory prefixes.|This is a close operational analogue of checking actions up to first divergence. The proposed duration result exploits an ordered family of interruptions with a common recovery rule. It does not implement simulator state restoration.|
|An and colleagues, [event-based communication loss in signal networks](https://doi.org/10.3141/2645-05), publisher abstract|Connect communication failure with actual traffic signal performance.|The field study addresses signal coordination and detection in recorded data. The simulated grids have no measured field occurrence probabilities.|
|[Segment tree search](https://cp-algorithms.com/data_structures/segment_tree.html), first exceeding element|Descending subtrees to find the first bound violation is standard.|Our implementation combines interval intersections for holds with next-failure tables for shifted samples. Shared-prefix replay in this repository scans affected decisions once per start and mode. It does not restore simulator checkpoints.|

## Citation tracing and checks against overclaiming

- Followed references 2 and 4 of [André, Coti and Nguyen's SynCoP presentation](https://drops.dagstuhl.de/storage/01oasics/oasics-vol044_syncop2015/OASIcs.SynCoP.2015.104/OASIcs.SynCoP.2015.104.pdf) to the inverse-method line and the 2010 cartography paper. Cross-checked the latter against the [IMITATOR bibliography](https://lsv.ens-paris-saclay.fr/Software/imitator/references.php) and its publisher record. The linked inverse-method PDF above is the earlier conference version.
- Followed the comparison to reference 1 in [Fribourg and Kühne, LSV-11-04](https://lsv.ens-paris-saclay.fr/Publis/RAPPORTS_LSV/PDF/rr-lsv-2011-04.pdf), related work on simulation coverage, to the Alur paper. This is the main reason to avoid presenting generalization from a discrete trace as a contribution in itself.
- Checked whether timing synthesis or generic prefix validation already explains the result. A fixed reference and an uncovered-point loop are well established. The defensible technical question is whether the common-prefix and immediate-recovery structure yields a simpler exact characterization with useful cost on this workload.
- The two strongest practical counterarguments remain. A small number of physical classes can make indexing overhead immaterial. A different method can save simulator steps by restoring checkpoints. Neither is resolved by the long-window matching ratio.

## Search record

Public web search, then inspection of primary publisher pages, author PDFs, research reports and cited references. The following English queries are reproducible search inputs. The result order and availability can change. No year filter was applied. The search favored directly relevant mechanisms with accessible primary evidence. Generic congestion control, routing, unrelated physical fault models and duplicate mirrors were screened out of the comparison. Search snippets alone were not treated as proof of technical absence.

```text
"behavioral cartography" parametric timed automata trace equivalence tiles André inverse method behavior
"Behavioral Cartography of Timed Automata" André Fribourg 2010 tile site:arxiv.org OR site:lsv.ens-paris-saclay.fr OR site:link.springer.com
"behavioral cartography" simulator black box partition equivalence regions simulation parameter traces symbolic execution sensitivity controllers hybrid systems
Alur "simulation coverage" hybrid systems symbolic initial states trajectory equivalence simulation testing symbolic analysis improving simulation coverage hybrid systems
"parametric timed pattern matching" signals matching intervals timed log monitoring Waga zone parametric signal temporal logic
"fault injection" "equivalence" temporal pruning model-implemented timing redundancy injection time fault duration cyber physical systems fault trace simulation pruning
"fault duration" "equivalence classes" transient injection duration equivalence fault injection timing equivalence pruning faults controller trace
"duration" "fault injection" "temporal" fault collapsing fault duration pruning simulations single transient timing fault critical windows equivalent fault injection
"Exhaustive" "simulator" Mancini Tronci disturbance scenarios state save restore system level formal verification simulations
checkpointing deterministic simulation trajectory reuse controller decisions simulation reruns guard edits prefixes fault injection campaigns
"outage duration" "packet loss" first divergence equivalent control action sequences hold last value communication networked controller single burst threshold fault timing simulation
"traffic signal" "communication loss" delay outages interruption impact signal control simulation duration connected vehicles event based data
```

This is a targeted review, not a systematic census or patent search. No conclusion is drawn from failure to retrieve a PDF. Outstanding work before any priority claim includes broader forward citation screening, checking equivalent results under different terminology and independent expert review. If an equivalent boundary theorem is located, recast the contribution around auditable application and measured limitations.
