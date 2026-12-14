import shutil

import pytest

from traffic_control.atlas.corridor import demand, network, simulate
from traffic_control.atlas.partition import Burst, interval


@pytest.mark.sumo
def test_real_trajectory_interval_against_delivery_replay(tmp_path):
    pytest.importorskip("libsumo")
    if not shutil.which("netconvert"):
        pytest.skip("requires SUMO netconvert")
    network(tmp_path)
    block = tmp_path/"block"
    block.mkdir()
    count = demand(block, 11, [3, 4, 5], 40)
    cfg = dict(horizon=80, minimum_green=5, yellow=3)
    for delay in (0, 3):
        runs = [simulate(block, block/f"{delay}_{n}", cfg, 11, count, Burst(22, n, delay))
                for n in range(8)]
        for frames, record in runs:
            lo, hi = interval(frames, 22, delay, 7)
            assert list(range(lo, hi+1)) == [n for n, (_, other) in enumerate(runs)
                                             if record["physical_sha256"] == other["physical_sha256"]]


@pytest.mark.sumo
def test_fast_expansion_matches_exhaustive_traffic_without_direct_directory(tmp_path):
    import json
    from traffic_control.atlas.study import accelerated, evaluate

    pytest.importorskip("libsumo")
    if not shutil.which("netconvert"):
        pytest.skip("requires SUMO netconvert")
    network(tmp_path)
    cfg = dict(horizon=80, minimum_green=5, yellow=3, demand_seconds=45,
               starts=[20, 30], max_length=4, extra_ticks=[0, 2])
    data = (cfg, 31, [3, 5, 4])
    accelerated(tmp_path/"fast", *data)
    evaluate(tmp_path/"check", *data, reverse=True)
    fast, reference = [json.loads((tmp_path/p/"cases.json").read_text()) for p in ("fast", "check")]
    assert len(fast) == 16
    for a, b in zip(fast, reference, strict=True):
        assert all(a[k] == b[k] for k in a if k != "physical_sha256")
