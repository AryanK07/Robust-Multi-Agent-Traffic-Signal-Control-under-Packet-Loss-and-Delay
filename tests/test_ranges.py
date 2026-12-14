from dataclasses import replace
import json
import random

import pytest

from traffic_control.atlas.corridor import Calendar
from traffic_control.atlas.partition import Burst, Frame, accepts, interval
from traffic_control.atlas.ranges import METHODS, ThresholdTree, allowed, bands
from traffic_control.atlas.study import NOMINAL, key
from traffic_control.atlas.warm import cases
from traffic_control.atlas.warm_compare import report


def test_inequality_directions_and_ties():
    for main in (True, False):
        for choice in (True, False):
            f = Frame(4, 2, main, True, 0, choice)
            lo, hi = allowed(f)
            for z in range(5):
                assert (lo <= z <= hi) == (accepts(f, z) == choice)
    with pytest.raises(ValueError):
        allowed(Frame(0, 0, False, False, 0, True))


def test_first_rejecting_subtree_even_with_padding_and_empty_intersections():
    rng = random.Random(6)
    for n in range(1, 40):
        values = [(rng.randrange(6), rng.randrange(5, 9)) for _ in range(n)]
        tree = ThresholdTree(values)
        for t in range(n):
            for z in range(10):
                expected = next((i for i in range(t, n) if not values[i][0] <= z <= values[i][1]), n)
                assert tree.first_failure(t, z) == expected


def test_bands_against_all_original_bounds_on_mixed_traces():
    rng = random.Random(4)
    for n in range(1, 18):
        trace = []
        for t in range(n):
            f = Frame(rng.randrange(6), rng.randrange(4), bool(t % 2), bool(t % 3), rng.randrange(6), False)
            trace.append(replace(f, switched=accepts(f, f.sample if n % 2 else rng.randrange(6))))
        for limit in range(1, n+1):
            starts, delays = range(n-limit+1), (0, 1, 2, 4, 18)
            target = {(s, d): interval(trace, s, d, limit) for s in starts for d in delays}
            for method in METHODS:
                assert bands(trace, starts, delays, limit, method) == target


def test_multiclass_closed_loop_and_priming():
    def sim(case):
        trace, cache, queue = [], Calendar(case), 4
        for t in range(16):
            value = (t+queue) % 5
            frame = Frame(queue, 1, True, t % 5 != 2, value, False)
            action = accepts(frame, cache.step(t, value)[1])
            trace.append(replace(frame, switched=action))
            queue = 4 if action else 2
        return trace, "".join(str(int(f.switched)) for f in trace)

    cfg = dict(prime=3, onsets=7, max_length=6, extra_ticks=[0, 1, 4])
    truth = {key(c): sim(c)[1] for c in [NOMINAL, *cases(cfg)]}
    assert len(set(truth.values())) > 1
    for method in METHODS:
        raw, traces = report(cfg, method, sim)
        assert json.loads(raw)["table"] == truth
        assert len(traces) == len(set(truth.values()))
