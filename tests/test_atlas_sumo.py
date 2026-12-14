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
