from pathlib import Path

import pytest

from traffic_control.atlas.partition import Burst


@pytest.fixture
def audit(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/"scripts"))
    import check_transfer
    import check_warm
    return check_transfer, check_warm


def test_corrupt_timer_history_is_rejected(audit):
    checker, _ = audit
    raw = [[4, 2, False, True, 1, True], [4, 2, False, False, 1, False]]
    cfg = dict(controller="extend", minimum_green=5, extension_seconds=4)
    valid = dict(writes=[[0, 1, 9, 10, 1, 5]])
    checker.timer_log(raw, valid, cfg)
    for bad in ([], [[0, 1, 9, 10, 1, 6]], [[0, 1, 13, 10, 1, 5]]):
        with pytest.raises(ValueError):
            checker.timer_log(raw, dict(writes=bad), cfg)
    raw[1][3] = True
    with pytest.raises(ValueError, match="lockout"):
        checker.timer_log(raw, valid, cfg)


def test_altered_eligible_count_and_opposite_threshold(audit):
    _, checker = audit
    raw = [[4, 2, False, False, 1, False], [4, 2, False, True, 3, True]]
    record = dict(actions="01", queue_seconds=6)
    case = Burst(1, 1, 0)
    assert checker.verify_frames(raw, case, record, 2, controller="extend") == [(1, 1, 3)]
    with pytest.raises(ValueError, match="invalid observation"):
        checker.verify_frames(raw, case, record, 2, controller="cut")
    raw[1][-1] = False
    with pytest.raises(ValueError, match="decision"):
        checker.verify_frames(raw, case, record, 2, controller="extend")


def test_overlapping_windows_are_not_distinct_decisions(audit):
    checker, _ = audit
    cfg = dict(prime=1, onsets=1, max_length=1, extra_ticks=[0, 4])
    table = {"0-0-0": dict(actions="010", queue_seconds=3),
             "1-1-0": dict(actions="000", queue_seconds=4),
             "1-1-4": dict(actions="000", queue_seconds=4)}
    altered = {c: [(1, 1, 2), (2, 0, 4)] for c in ("1-1-0", "1-1-4")}
    rows, pivots = checker.summarize(cfg, table, altered)
    assert len(pivots) == 1 and pivots[0]["loss"] == pivots[0]["delay"] == 1
    assert [r["eligible_changes"] for r in rows] == [1, 1]
    altered["1-1-4"] = []
    with pytest.raises(ValueError, match="without altered"):
        checker.summarize(cfg, table, altered)


def test_zero_margin_has_different_reachability_for_cut_and_extend(audit):
    checker, _ = audit
    raw = [[a, 2, True, True, 0, False] for a in (0, 2, 4)]
    for controller, expected in (("cut", [False, True, True]), ("extend", [False, False, True])):
        rows = list(checker.eligible_ticks(controller, "block", raw))
        assert [row["count_sensitive"] for row in rows] == expected
