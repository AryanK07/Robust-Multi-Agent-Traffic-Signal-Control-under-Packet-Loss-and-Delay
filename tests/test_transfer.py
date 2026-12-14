import csv
import gzip
from pathlib import Path

import pytest
import yaml

from traffic_control.atlas.partition import Frame, accepts
from traffic_control.atlas.public_network import extension_target
from traffic_control.atlas.warm import NOMINAL, cases, rollout

ROOT = Path(__file__).resolve().parents[1]


def config():
    cfg = yaml.safe_load((ROOT/"configs/atlas_transfer.yaml").read_bytes())
    cfg["networks"] = yaml.safe_load((ROOT/"configs/atlas_external.yaml").read_bytes())["networks"]
    return cfg


def test_deadline_guard_and_opposite_comparison():
    cfg = config()
    assert extension_target(1, 41, 42, True, cfg) == 5
    for remaining, elapsed, nominal, green in [(1, 45, 42, True), (1, 4, 5, True),
                                                (2, 40, 42, True), (1, 41, 42, False)]:
        assert extension_target(remaining, elapsed, nominal, green, cfg) is None
    for cut, expected in [(True, [False, False, True]), (False, [True, False, False])]:
        f = Frame(4, 2, cut, True, 0, False)
        assert [accepts(f, z) for z in (1, 2, 3)] == expected


def test_fresh_periods_and_priming():
    cfg = config()
    assert len(cases(cfg)) == 1800
    for start, _ in cfg["periods"]:
        assert all(start+220 <= a or start >= b for a, b in
                   [(0, 200), (300, 520), (900, 1120), (1500, 1720), (1800, 3600)])
    assert min(c.start for c in cases(cfg)) == cfg["prime"] > 0


@pytest.mark.sumo
def test_old_digest_and_actual_extension_on_prior_period():
    pytest.importorskip("libsumo")
    folder = ROOT/"results/outage_atlas/inputs-v1"
    if not (folder/"ingolstadt7/ingolstadt7.sumocfg").is_file():
        pytest.skip("optional public network inputs")
    block = ("ingolstadt7", 300, 94101)
    cfg = config()
    with gzip.open(ROOT/"docs/redesign/warm_v1/outcomes.csv.gz", "rt") as stream:
        original = next(row for row in csv.DictReader(stream)
                        if row["block"] == "ingolstadt7-300-94101" and row["case"] == "0-0-0")
    _, result = rollout(folder, dict(cfg, controller="cut"), block, NOMINAL)
    assert all(str(v) == original[k] for k, v in result.items() if k != "writes")
    trace, ext = rollout(folder, dict(cfg, controller="extend"), block, NOMINAL)
    assert ext["writes"]
    for t, _, elapsed, nominal, before, after in ext["writes"]:
        assert before == 1 and after == 5 and elapsed+before == nominal
        assert trace[t].switched
        assert all(not f.eligible for f in trace[t+1:t+5])
