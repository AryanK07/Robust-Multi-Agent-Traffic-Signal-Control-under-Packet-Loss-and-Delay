from dataclasses import replace
import random

import pytest

from traffic_control.atlas.corridor import Calendar
from traffic_control.atlas.indexed import ARMS, Index
from traffic_control.atlas.partition import Burst, Frame, accepts, interval
from traffic_control.atlas.pilot import check, measure, run_block
from traffic_control.atlas.public_network import inputs, movement_lanes
from traffic_control.atlas.study import grid


CFG = dict(starts=[0, 1, 3], max_length=5, extra_ticks=[0, 1, 8],
           timing_rounds=3, dense_rounds=2, dense_limit=6)


def rollout(case):
    calendar = Calendar(case)
    trace = []
    queue = 2
    for t in range(8):
        frame = Frame(queue, 1, True, t % 3 != 2, (t + queue) % 5, False)
        choice = accepts(frame, calendar.step(t, frame.sample)[1])
        trace.append(replace(frame, switched=choice))
        queue = 3 if choice else 1
    return trace, dict(actions=tuple(f.switched for f in trace), queue_seconds=sum(f.main_queue for f in trace))


def test_index_equals_calendar_even_after_an_action_changes():
    rows = {c: rollout(c) for c in grid(CFG)}
    assert len({m["actions"] for _, m in rows.values()}) > 1
    for trace, outcome in rows.values():
        index = Index(trace)
        for case, (_, other) in rows.items():
            args = (case.start, case.extra, CFG["max_length"])
            assert index.band(*args) == interval(trace, *args)
            assert index.replay(case) == (other == outcome)


def test_complete_paired_trial_and_negative_control(tmp_path):
    block = run_block(tmp_path/"trial", CFG, "sensitive", rollout, random.Random(2))
    assert block["dense"]["cases"] == 54
    assert len(block["times"]) == 9
    rows = [measure(arm, grid(CFG), rollout) for arm in ARMS]
    with pytest.raises(ValueError, match="negative control"):
        check(rows, CFG, "fixed")
    rows[-1]["table"]["0-0-0"]["queue_seconds"] += 1
    with pytest.raises(ValueError, match="discrepancy"):
        check(rows, CFG, "sensitive")


def test_shared_lanes_and_tampered_data(tmp_path):
    links = [[("a", "x", "")], [("a", "y", "")], [("b", "x", "")]]
    assert movement_lanes(links, "rgR") == (["a"], ["b"], ["x", "y"])
    (tmp_path/"city").mkdir()
    (tmp_path/"city"/"file").write_bytes(b"changed")
    cfg = dict(revision="test", networks={"city": {"sha256": {"file": "wrong"}}})
    with pytest.raises(ValueError, match="unexpected input"):
        inputs(tmp_path, cfg, fetch=True)


def test_invalid_windows_fail_closed():
    trace, _ = rollout(Burst(0, 0, 0))
    with pytest.raises(ValueError):
        Index(trace).band(1, 0, 8)
    with pytest.raises(ValueError):
        Index(trace).replay(Burst(8, 1, 2))


def test_first_divergence_distinguishes_ineligible_and_nonpivotal_inputs():
    from scripts.check_external import opportunities

    # A missing count cannot matter on mandatory green, or with a wide margin.
    raw = [(0, 0, True, False, 1, False), (6, 0, True, True, 2, False),
           (2, 0, True, True, 3, True)]
    assert opportunities(raw, [Burst(t, 1, 0) for t in range(3)]) == dict(
        windows=3, differing_input=3, during_eligibility=2, first_divergence=1)


def test_timing_rule_uses_medians_and_both_cities():
    from scripts.check_external import summary

    blocks = []
    for name, atlas_time in [("a", 0.5), ("b", 1.01)]:
        times = [dict(arm=arm, wall=1, cpu=1, runs=3) for arm in ARMS if arm != "atlas"]
        times.extend(dict(arm="atlas", wall=t, cpu=1, runs=2) for t in (0.1, atlas_time, 100))
        blocks.append(dict(name=name+"-1", policy="sensitive", changed=1, times=times))
    rows, useful, timing = summary(blocks, {"networks": ["a", "b"]})
    assert rows[-1]["wall"] == 1.51
    assert useful and not timing
