from pathlib import Path

import pytest
import yaml

from traffic_control.atlas.partition import Burst
from traffic_control.atlas.warm import blocks, cases, jobs, read_reference, reference, rollout

ROOT = Path(__file__).resolve().parents[1]


def config():
    cfg = yaml.safe_load((ROOT/"configs/atlas_warm.yaml").read_bytes())
    cfg["networks"] = yaml.safe_load((ROOT/"configs/atlas_external.yaml").read_bytes())["networks"]
    return cfg


def test_operating_grid_and_partitions(tmp_path):
    cfg = config()
    assert len(list(blocks(cfg))) == 6
    windows = cases(cfg)
    assert len(set(windows)) == 1800
    assert min(c.start for c in windows) == 30
    assert max(c.start+c.length for c in windows) == 129
    parts = list(jobs(ROOT, cfg, tmp_path, next(blocks(cfg))))
    all_cases = [c for job in parts for c in job[-2]]
    assert len(set(all_cases)) == len(all_cases) == 1801


@pytest.mark.sumo
def test_prime_preserves_last_packet_and_raw_shards(tmp_path):
    pytest.importorskip("libsumo")
    root = ROOT/"results/outage_atlas/inputs-v1"
    if not (root/"cologne3"/"cologne3.sumocfg").is_file():
        pytest.skip("optional pinned public inputs")
    # Development time prefix, excluded from the prospective blocks.
    block = ("cologne3", 0, 12001)
    cfg = dict(config(), prime=8, onsets=2, tail=10, max_length=1, workers=1, warmup=60)
    with pytest.raises(ValueError):
        rollout(root, cfg, block, Burst(7, 1, 0))
    job, = jobs(root, cfg, tmp_path, block)
    assert reference(job) == 5
    data = list(read_reference(job[-1].parent))
    assert len(data) == 5
    assert all(r["frames"][:8] == data[0]["frames"][:8] for r in data)
    with pytest.raises(RuntimeError):
        reference(job)
