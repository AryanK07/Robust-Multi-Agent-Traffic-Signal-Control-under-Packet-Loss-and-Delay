# Independent review worksheet

**Review status, 14 December 2026.** No independent investigator has completed this worksheet. The hosted reproduction and local automated checks use project code. Please record the reviewed commit, environment, any deviations and the first discrepant case. Leave unresolved questions open.

## Manual check before using the matcher

Read the [contract and derivation](FORMAL_ANALYSIS.md). The intervention is the accepted timer adjustment. All cases below start at tick 7, with a four-tick transmission delay for the affected generations. The timer can be extended at tick 11 if the received outgoing count is strictly less than 2. Compare lengths four and five. Remember that the burst excludes its end tick.

1. **Falling.** Outgoing counts at ticks 7 and 11 are 3 and 1. For each length, identify the newest generation available at tick 11. Which length grants the extension? At what tick do the two runs first differ?
2. **Tie.** Repeat with counts 1 and 2. Does equality grant an extension? Can the delayed count reverse the healthy decision in the opposite direction?

Inspect the two 32-tick records for each profile after the [offline rebuild](RELEASE.md). This short example only reads recorded fields.

```python
import gzip
import json
from pathlib import Path

base = Path("results/outage_atlas/review_rc1/boundary_001/reference")
for profile in ("falling", "tie"):
    with gzip.open(base/profile/"0.jsonl.gz", "rt") as stream:
        for row in map(json.loads, stream):
            if row["case"] in ("7-4-4", "7-5-4"):
                print(profile, row["case"], [row["frames"][t][4] for t in (7, 11)],
                      row["outcome"]["actions"], row["outcome"]["writes"])
```

**Check your answer.** At length four, generation 11 wins over delayed generation 7. At length five, generation 11 is delayed and generation 7 is newest. Falling grants at four and withholds at five. Tie withholds at four and grants at five. The difference occurs at tick 11 in each example, so the cut is after length four. A grant changes the remaining time from one to five seconds. Verify the lockout on the next four frames. Cross-check the [case table](boundary_v1/cases.csv) and [reported cuts](boundary_v1/audit.json).

## Try to break the result

- Prove or refute the following step without invoking the implementation. After recovery, every new packet wins against all older arrivals. If no accepted action has differed, can any permitted physical state differ? Inspect how eligibility and timer targets enter the claim.
- Now add a hidden Boolean initially false. During two ineligible ticks, toggle it for every positive received count. Generate 1 at both ticks, use an empty cache initially and lose the first zero, one or two packets. At tick two execute the hidden bit. The three bit sequences during lockout end false, true, false. Lengths zero and two agree but length one differs. Explain why a single interval is invalid here. Compare the [executable counterexample](../../tests/test_duration.py) only after reasoning by hand.
- Independently group a block by its full action strings. Count distinct controller, block and first-tick combinations. Check whether equal actions ever hide different observed outcomes. Identify what a digest cannot establish.
- Separate simulation savings shared by all grouping methods from the cost of the tree. Check both panels in the [release notes](RELEASE.md). Look for a shorter-window loss, a memory penalty and a failed physical runtime criterion.
- Check overlap with [behavioral cartography and trace generalization](PRIOR_ART.md). Identify a prior theorem implying the exact duration result if one is known. Record whether the application and artifact would remain valuable in that case.

## Return record

|Field|Reviewer entry|
|---|---|
|Name, affiliation, independence and date|Pending|
|Revision, OS, Python, SUMO, archive hashes|Pending|
|Hand calculations and first different tick|Pending|
|Counterexample and assumptions challenged|Pending|
|Independent implementation or commands run|Pending|
|Discrepancies, file paths, reproduction steps|Pending|
|Prior work, assessment and remaining concerns|Pending|

No user or reviewer signature is implied by a passing test. Preserve failing traces and send a separate review record without editing original measurements.
