# Venue and evidence review, 14 December 2026

**Recommended working target — SIMULATION, Transactions of the Society for Modeling and Simulation International.** The core question is when a simulator must execute another trajectory to classify a transient fault. The strongest fit is a methodology article with a traffic-control demonstration. This assessment covers fit and submission constraints. No editor has assessed the work.

## Comparison on the same criteria

|Venue and scope|Recent example|Fit of the contribution|Main objection to address|
|---|---|---|---|
|[SIMULATION](https://scs.org/publications/), general modeling and simulation methods|[Canuman et al., 2026](https://doi.org/10.1177/00375497261449259) study an approximate parallel simulator for healthcare workloads.|The evaluation of simulation cost in a specific application has precedent. Our question concerns exact duration classifications under a restricted channel model.|Explain the general result independently of SUMO. Show the no-reuse worst case and the failed physical runtime comparison. The example uses a different technique and supplies no direct baseline.|
|[IEEE Transactions on Intelligent Transportation Systems](https://ieee-itss.org/pub/t-its/), includes transportation simulation and evaluation|[Hierarchical Predictive Control of Network Traffic Signals Using Link Transmission Model With Queue Dynamics, 2025](https://ieeexplore.ieee.org/document/11010837/) addresses signal control and queue spillback.|Traffic signals and interruptions are relevant. The artifact answers a simulation-testing question.|A traffic-performance paper would need stronger evidence of operational relevance. The few changed decisions and short local exposure measures do not establish network-wide effects.|
|[International Journal on Software Tools for Technology Transfer](https://link.springer.com/journal/10009/aims-and-scope), tools and rigorous engineering of reliable systems|[Correct-by-construction instantiation of abstract scenarios, 2025](https://doi.org/10.1007/s10009-025-00827-9) studies constrained automotive simulation scenarios.|The model contract and executable counterexample fit verification interests.|A stronger case for reusable tooling would show transfer beyond the current SUMO adapter and address related parameter synthesis techniques in more depth.|

The examples establish topical context only. The [prior-art matrix](PRIOR_ART.md) is the relevant review for technical overlap. Behavioral cartography already uses uncovered representatives. Generalizing an observed execution also has precedents. The claim to examine is the exact recovery of all fixed-start duration boundaries and first unequal ticks from one maximal burst under the stated recovery assumptions. Its specialization may be too elementary for some reviewers. Do not claim priority.

## Submission checks for the recommended target

Checked the journal's [live author guidelines](https://journals.sagepub.com/author-instructions/SIM), the [society scope](https://scs.org/publications/) and [Sage AI policy](https://www.sagepub.com/journals/publication-ethics-policies/artificial-intelligence-policy). Recheck these pages and the submission portal before any submission.

- Select original research. Word is preferred and LaTeX is accepted. Use a single-paragraph 150–200 word abstract, at least five relevant keywords and Sage Vancouver references. No general manuscript word cap was identified on the instructions page. Record actual counts and confirm any portal limits.
- Number figures in appearance order. Supply 300 dpi artwork. The current 150 dpi previews are for review only. Generate submission files from the verified records if drafting is approved. Check applicable reporting guidance and document which, if any, checklist fits a computational study.
- Provide the journal's declaration headings covering ethics, participation, publication consent, conflicts, funding and data access. Explain inapplicability where warranted. Confirm institutional requirements with the human authors. Link shareable artifacts and explain upstream data access and any restrictions.
- Material AI assistance in literature research, coding, analysis and visualization must be disclosed. Maintain an accurate record of contributions for Methods or Acknowledgments. Human authors must check the evidence, make the scientific judgments, author and approve the work, and take responsibility. Sage disallows generating a submission or data through a series of prompts. The simulations produced the measurements. Do not submit a turnkey AI-generated paper or list an AI system as an author.
- The journal lists single-anonymized review and accepts preprints. Provide the preprint DOI if used and follow the restriction on posting updates during review. Submit via the Sage Track link in the instructions only with all authors' consent. Confirm names, affiliations, corresponding author, contributions, rights and institutional clearance. ORCID linking is encouraged.
- Standard publication has no listed submission or publication fee. Optional open access and requested print color can cost extra. No paid route, account creation, preprint or submission has been authorized.

## What can be defended

|Point to review|Evidence|Boundary of interpretation|
|---|---|---|
|One interval of compatible durations for a reference|[Contract and derivation, sections 1–3](FORMAL_ANALYSIS.md), [negative example](../../tests/test_duration.py)|Fixed start and mode, newest generation wins, immediate recovery and deterministic action-mediated feedback. A hidden latch can destroy contiguity.|
|First difference and class boundaries from one longest burst|[Section 4](FORMAL_ANALYSIS.md), [archived city checks](duration_check.json), [designed cases](boundary_v1/audit.json)|A longest run identifies cuts. It does not reconstruct later traffic in another class. The city comparison is retrospective.|
|Equivalent representatives recover measured outcomes|[Operating](warm_v1/report.md), [transfer](transfer_v1/report.md), [boundary](boundary_v1/report.md)|All three grouped methods found the same classes. Finite agreement is conditional on resets, controller and observed variables.|
|The tree reduces the cost of compact matching on the two long-cap city inputs|[Build, query, expansion and peak allocations](boundary_v1/scaling.csv), [complete timings](warm_v1/times.csv)|Includes preprocessing. At short caps prefix replay can be faster. The tree costs memory. Complete evaluation missed the runtime target.|
|Interruption can change an extension decision|[Designed fixture](BOUNDARY_FINDINGS.md), [inactive transfer results](transfer_v1/blocks.csv)|Mechanism coverage is confined to constructed cases. No external frequency, safety or traffic benefit follows.|
|Results can be checked from stored evidence|[Archive verifier](../../scripts/review_atlas.py), [hosted comparison](REPRODUCTION_RESULT.md)|The hosted check concerned only the operating study. No independent reviewer has signed off.|

**Decision rule.** Recommend a human-led methods draft if the clean release audit passes and the authors accept these limits. Revisit the framing if a reviewer identifies an equivalent prior result. Stop for a material reproducibility or correctness discrepancy. Additional campaigns seeking a positive runtime or traffic outcome are unwarranted.
