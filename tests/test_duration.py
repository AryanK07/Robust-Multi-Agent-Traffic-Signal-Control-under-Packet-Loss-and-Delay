"""Executable examples and counterexamples for the single-burst characterization."""

from dataclasses import replace
import csv
import gzip
from itertools import combinations, product
import json
from pathlib import Path

import pytest

from traffic_control.atlas.corridor import Calendar
from traffic_control.atlas.duration import duration_cuts
from traffic_control.atlas.partition import Burst, Frame, accepts, cover, interval


def feedback(case, bits):
    """The independent calendar and physical state both advance after a choice."""
    cache, trace, state = Calendar(case), [], 0
    for t, bit in enumerate(bits):
        sample = 2*bit + state
        f = Frame(2, 1, t % 2 == 0, t != 2, sample, False)
        _, received = cache.step(t, sample)
        action = accepts(f, received)
        trace.append(replace(f, switched=action))
        state ^= int(action)
    return trace


def test_longest_predicts_every_first_difference_even_with_feedback():
    found_multiple = False
    for bits in product((0, 1), repeat=6):
        for s, d in product(range(3), (0, 1, 2, 4, 9)):
            traces = [feedback(Burst(s, n, d), bits) for n in range(5)]
            cuts = duration_cuts(traces[-1], Burst(s, 4, d))
            found_multiple |= len(cuts) >= 2
            for a, b in combinations(range(5), 2):
                predicted = next((s+k for k in cuts if a <= k < b), None)
                actual = next((t for t, (x, y) in enumerate(zip(traces[a], traces[b]))
                               if x.switched != y.switched), None)
                assert predicted == actual
                assert (predicted is None) == (traces[a] == traces[b])
    assert found_multiple


def test_dense_loss_grid_can_have_no_reuse():
    def run(case):
        cache, frames = Calendar(case), []
        for t in range(8):
            f = Frame(t, 0, True, True, t+1, False)
            frames.append(replace(f, switched=accepts(f, cache.step(t, f.sample)[1])))
        return frames

    grid = [Burst(s, n, 0) for s in range(5) for n in range(1, 5)]
    owners, certificates = cover(grid, run)
    assert len(certificates) == len(grid)+1
    assert all(k == v for k, v in owners.items())
    assert duration_cuts(run(Burst(2, 4, 0)), Burst(2, 4, 0)) == (0, 1, 2, 3)


def test_rejected_request_latch_can_destroy_contiguity():
    # Unsupported controller. Every positive input during lockout toggles a latch.
    def actual(length):
        cache, latch = Calendar(Burst(0, length, 0)), False
        for t in range(2):
            latch ^= bool(cache.step(t, 1)[1])
        return False, False, latch

    healthy = [Frame(0, 0, True, False, 1, False)]*2 + [Frame(0, 0, True, True, 0, False)]
    assert actual(0) == tuple(f.switched for f in healthy)
    assert {n for n in range(3) if actual(n) == actual(0)} == {0, 2}
    assert interval(healthy, 0, 0, 2) == (0, 2)  # falsely includes 1 if the latch is hidden


def test_checker_refuses_bad_witness_and_handles_zero_duration():
    trace = [Frame(0, 0, True, True, 1, True)]
    assert duration_cuts(trace, Burst(0, 0, 0)) == ()
    with pytest.raises(ValueError, match="inconsistent"):
        duration_cuts(trace, Burst(0, 1, 0))
    with pytest.raises(ValueError, match="outside"):
        duration_cuts(trace, Burst(0, 2, 0))


@pytest.mark.parametrize("study,source", [("warm", "warm_v1/outcomes.csv.gz"),
                                           ("transfer", "transfer_v1/cases.csv.gz")])
def test_published_cuts_match_adjacent_actions_without_local_raw_data(study, source):
    """Check the exported boundaries from the committed action strings alone."""
    docs = Path(__file__).resolve().parents[1]/"docs/redesign"
    summary = json.loads((docs/"duration_check.json").read_bytes())[study]
    actions = {}
    with gzip.open(docs/source, "rt", encoding="utf8") as stream:
        for row in csv.DictReader(stream):
            name = row.get("controller", "cut")+"-"+row["block"]
            actions.setdefault(name, {})[row["case"]] = row["actions"]
    assert set(actions) == set(summary["blocks"])
    for name, table in actions.items():
        groups = {}
        for label, sequence in table.items():
            s, length, d = label.split("-")
            if int(length):
                groups.setdefault(f"{s}-{d}", {0: table["0-0-0"]})[int(length)] = sequence
        expected = {}
        for label, lengths in groups.items():
            assert set(lengths) == set(range(max(lengths)+1))
            cuts = [i for i in range(max(lengths)) if lengths[i] != lengths[i+1]]
            if cuts:
                expected[label] = cuts
        assert len(groups) == summary["blocks"][name]["groups"]
        assert expected == summary["blocks"][name]["nonempty_cuts"]
