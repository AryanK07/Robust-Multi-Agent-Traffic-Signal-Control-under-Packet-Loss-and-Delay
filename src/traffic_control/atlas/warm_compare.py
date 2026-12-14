"""Identical reporting and randomized timing for three independent grouping arms."""

from dataclasses import astuple
import gzip
import json
import random
from time import perf_counter, process_time

from .ranges import METHODS, bands
from .study import NOMINAL, key
from .warm import blocks, cases, rollout


def report(cfg, method, simulate):
    """Expand the first uncovered representatives. No exhaustive inputs."""
    windows = cases(cfg)
    starts = range(cfg["prime"], cfg["prime"]+cfg["onsets"])
    owners, observations, certificates, traces = {}, {}, {}, {}
    pending = set(windows)
    order = iter(windows)
    rep = NOMINAL
    while pending:
        trace, record = simulate(rep)
        label = key(rep)
        observations[label] = record
        traces[label] = trace
        limits = bands(trace, starts, cfg["extra_ticks"], cfg["max_length"], method)
        certificates[label] = {f"{s}-{d}": bounds for (s, d), bounds in limits.items()}
        covered = set()
        for c in pending:
            bounds = limits[c.start, c.extra]
            if bounds and bounds[0] <= c.length <= bounds[1]:
                covered.add(c)
                owners[key(c)] = label
        if rep != NOMINAL and rep not in covered:
            raise ValueError("representative not covered")
        pending -= covered
        if pending:
            rep = next(c for c in order if c in pending)
    owners[key(NOMINAL)] = key(NOMINAL)
    table = {c: observations[r] for c, r in owners.items()}
    payload = json.dumps(dict(owners=owners, table=table, certificates=certificates),
                         separators=(",", ":"), sort_keys=True, allow_nan=False)
    return payload, traces


def timed(root, cfg, out):
    rng = random.Random(cfg["shuffle_seed"])
    for block in blocks(cfg):
        path = out/"-".join(map(str, block))
        path.mkdir()
        expected = None
        times = []
        for i in range(cfg["repeats"]):
            for method in rng.sample(METHODS, len(METHODS)):
                cpu, wall = process_time(), perf_counter()
                data, traces = report(cfg, method, lambda c: rollout(root, cfg, block, c))
                duration, used = perf_counter()-wall, process_time()-cpu
                label = f"{i}-{method}"
                times.append(dict(arm=method, round=i, runs=len(traces), wall=duration, cpu=used))
                with gzip.open(path/f"{label}.json.gz", "xt", encoding="utf8") as stream:
                    stream.write(data)
                with gzip.open(path/f"{label}.frames.gz", "xt", encoding="utf8") as stream:
                    json.dump({k: [astuple(f) for f in v] for k, v in traces.items()}, stream)
                if expected is not None and data != expected:
                    raise ValueError(f"disagreement in {block} {label}")
                expected = data
        (path/"times.json").write_text(json.dumps(times), encoding="utf8")
        print(block, "completed paired timings", flush=True)


def scaling(root, cfg, out):
    rng = random.Random(cfg["shuffle_seed"])
    spec = cfg["scaling"]
    for city in cfg["networks"]:
        block = city, spec["offset"], spec["seed"]
        trace, outcome = rollout(root, cfg, block, NOMINAL, scaling=True)
        result = dict(frames=[astuple(f) for f in trace], outcome=outcome, rows=[], bands={})
        for limit in spec["limits"]:
            starts = range(cfg["prime"], len(trace)-limit+1)
            target = None
            for i in range(spec["repeats"]):
                for method in rng.sample(METHODS, len(METHODS)):
                    cpu, wall = process_time(), perf_counter()
                    current = bands(trace, starts, cfg["extra_ticks"], limit, method)
                    elapsed, used = perf_counter()-wall, process_time()-cpu
                    result["rows"].append(dict(arm=method, limit=limit, round=i, wall=elapsed, cpu=used))
                    if target is not None and current != target:
                        raise ValueError(f"scaling disagreement in {city} {limit} {method}")
                    target = current
                    del current
            result["bands"][limit] = {f"{s}-{d}": band for (s, d), band in target.items()}
        with gzip.open(out/f"{city}.json.gz", "xt", encoding="utf8") as stream:
            json.dump(result, stream)
        print(city, "completed scaling checks", flush=True)
