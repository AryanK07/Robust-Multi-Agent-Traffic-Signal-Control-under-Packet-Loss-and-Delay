"""Disjoint time slices and durable reference runs for the operating study."""

from dataclasses import astuple
import gzip
import json
from pathlib import Path

from .partition import Burst
from .public_network import _observe
from .study import NOMINAL, key


def blocks(cfg):
    for city in cfg["networks"]:
        for offset, seed in cfg["periods"]:
            yield city, offset, seed


def cases(cfg):
    return [Burst(t, n, d)
            for t in range(cfg["prime"], cfg["prime"] + cfg["onsets"])
            for n in range(1, cfg["max_length"] + 1) for d in cfg["extra_ticks"]]


def rollout(root, cfg, block, burst, *, scaling=False):
    """Keep decisions and traffic observations identical to the pinned public pilot."""
    import libsumo as sim

    city, offset, seed = block
    net = cfg["networks"][city].copy()
    net["begin"] += offset
    horizon = (cfg["scaling"]["horizon"] if scaling else
               cfg["prime"] + cfg["onsets"] + cfg["tail"])
    if burst.length and (burst.start < cfg["prime"] or burst.start+burst.length > horizon):
        raise ValueError("interruption outside controlled period")
    sim.start(["sumo", "-c", str(root/city/f"{city}.sumocfg"), "--seed", str(seed),
               "--begin", str(net["begin"]), "--no-step-log", "--time-to-teleport",
               "-1", "--step-length", "1"])
    try:
        return _observe(sim, net, dict(cfg, horizon=horizon), "sensitive", burst)
    finally:
        sim.close()


def reference(job):
    """One independent file per worker task. Never re-use a SUMO trajectory."""
    root, cfg, block, shard, group, path = job
    current = NOMINAL
    try:
        with gzip.open(path, "xt", encoding="utf8") as stream:
            for current in group:
                trace, record = rollout(root, cfg, block, current)
                row = dict(case=key(current), outcome=record, frames=[astuple(f) for f in trace])
                stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    except Exception as exc:
        raise RuntimeError(f"failed at {block} shard {shard} case {current}") from exc
    return len(group)


def jobs(root, cfg, out, block):
    folder = out/"-".join(map(str, block))
    folder.mkdir()
    all_cases = [NOMINAL, *cases(cfg)]
    for i in range(cfg["workers"]):
        yield root, cfg, block, i, all_cases[i::cfg["workers"]], folder/f"{i}.jsonl.gz"


def read_reference(folder: Path):
    for file in sorted(folder.glob("*.jsonl.gz")):
        with gzip.open(file, "rt", encoding="utf8") as stream:
            for line in stream:
                yield json.loads(line)
