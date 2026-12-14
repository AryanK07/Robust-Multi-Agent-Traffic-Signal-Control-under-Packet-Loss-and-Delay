from pathlib import Path

import pytest

from traffic_control.atlas.partition import Burst


@pytest.fixture
def checker(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/"scripts"))
    import check_warm
    return check_warm


def test_stale_arrival_never_wins_over_fresh_reading(checker):
    # Delayed generation 1 arrives at 3, after generation 2 was delivered.
    raw = [[2, 2, True, True, z, False] for z in (0, 3, 0, 0)]
    case = Burst(1, 1, 2)
    record = dict(queue_seconds=8, actions="0000")
    checker.verify_frames(raw, case, record, len(raw))
    raw[3][-1] = True
    with pytest.raises(ValueError, match="decision"):
        checker.verify_frames(raw, case, record, len(raw))


def test_detect_missing_matches_and_incorrect_zero(checker):
    cfg = dict(prime=1, onsets=1, max_length=2, extra_ticks=[0])
    table = {"0-0-0": dict(actions="000"), "1-1-0": dict(actions="000"),
             "1-2-0": dict(actions="001")}
    certs = {"0-0-0": {"1-0": [0, 1]}, "1-2-0": {"1-0": [2, 2]}}
    checker.check_bands(cfg, certs, table)
    for wrong in ([0, 0], [1, 1], [0, 2], None):
        certs["0-0-0"]["1-0"] = wrong
        with pytest.raises(ValueError, match="band discrepancy"):
            checker.check_bands(cfg, certs, table)


def test_no_pooled_win_if_tree_slower_in_one_city(checker):
    rows = [dict(block=city, arm=arm, wall=t)
            for city, tree in (("a", 1.01), ("b", 0.1))
            for arm, t in (("tree", tree), ("prefix", 1.0), ("atlas", 2.0))]
    assert not checker.comparison(rows, ["a", "b"])["passed"]
    rows[0]["wall"] = 0.89
    assert checker.comparison(rows, ["a", "b"])["passed"]
