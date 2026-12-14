"""Paired benchmarking and exhaustive correctness checks for the external pilot."""

import json
from dataclasses import astuple
from time import perf_counter, process_time

from .indexed import ARMS, Index, execute, group, matches
from .partition import Frame, interval
from .study import NOMINAL, grid, key


def measure(arm, cases, simulate):
    traces = {}

    def run(case):
        traces[case], record = simulate(case)
        return traces[case], record

    cpu, wall = process_time(), perf_counter()
    owners, records, certs = execute(arm, cases, run)
    owners[NOMINAL] = NOMINAL
    table = {c: records[owners[c]] for c in [NOMINAL, *cases]}
    elapsed, used = perf_counter()-wall, process_time()-cpu
    return dict(arm=arm, wall=elapsed, cpu=used, runs=len(records),
                owners={key(c): key(r) for c, r in owners.items()},
                table={key(c): m for c, m in table.items()},
                bounds={key(r): {f"{s}-{d}": b for (s, d), b in bands.items()}
                        for r, bands in certs.items()},
                traces={key(r): [astuple(f) for f in trace] for r, trace in traces.items()})


def check(block, cfg, policy):
    """Recompute memberships for every window, including previously covered classes."""
    oracle = next(r["table"] for r in block if r["arm"] == "exhaustive")
    cases = grid(cfg)
    if set(oracle) != {key(c) for c in [NOMINAL, *cases]}:
        raise ValueError("incomplete oracle")
    classes = {m["actions"] for m in oracle.values()}
    if policy != "sensitive" and len(classes) != 1:
        raise ValueError("negative control changed")
    groups = group(cases)
    healthy = oracle[key(NOMINAL)]
    for result in block:
        arm = result["arm"]
        if result["table"] != oracle:
            raise ValueError(f"traffic or action discrepancy in {arm}")
        owners = result["owners"]
        if set(owners) != set(oracle) or any(oracle[c] != oracle[r] for c, r in owners.items()):
            raise ValueError("invalid assignment")
        if set(owners.values()) != set(result["traces"]) or len(result["traces"]) != result["runs"]:
            raise ValueError("invalid run count")
        if arm in ("atlas", "replay") and result["runs"] != len(classes):
            raise ValueError("split or missing action class")
        if arm == "atlas":
            for rep, raw in result["traces"].items():
                trace = [Frame(*row) for row in raw]
                index = Index(trace)
                for (s, d), members in groups.items():
                    limit = cfg["max_length"]
                    band = index.band(s, d, limit)
                    if band != interval(trace, s, d, limit):
                        raise ValueError("indexed and original intervals disagree")
                    for c in members:
                        match = bool(band and band[0] <= c.length <= band[1])
                        if match != (oracle[key(c)]["actions"] == oracle[rep]["actions"]):
                            raise ValueError(f"wrong membership at {c} for {rep}")
    deltas = [oracle[key(c)]["queue_seconds"]-healthy["queue_seconds"] for c in cases]
    return dict(classes=len(classes), healthy_queue=healthy["queue_seconds"],
                changed=sum(oracle[key(c)]["actions"] != healthy["actions"] for c in cases),
                lower=sum(d < 0 for d in deltas), higher=sum(d > 0 for d in deltas),
                min_delta=min(deltas), max_delta=max(deltas))


def dense(trace, cfg, rng):
    limit = cfg["dense_limit"]
    groups = group(grid(dict(cfg, starts=range(len(trace)-limit+1), max_length=limit)))
    timings = []
    for _ in range(cfg["dense_rounds"]):
        results = {}
        for arm in rng.sample(["replay", "atlas"], 2):
            start = perf_counter()
            results[arm], _ = matches(trace, groups, arm == "replay")
            timings.append(dict(arm=arm, wall=perf_counter()-start))
        if results["atlas"] != results["replay"]:
            raise ValueError("dense membership discrepancy")
    return dict(timings=timings, matches=len(results["atlas"]),
                cases=sum(len(c) for c in groups.values()))


def run_block(path, cfg, policy, simulate, rng):
    path.mkdir()
    cases = grid(cfg)
    block = []
    rounds = cfg["timing_rounds"] if policy == "sensitive" else 1
    for i in range(rounds):
        arms = ARMS if not i else ("atlas", "replay")
        for arm in rng.sample(arms, len(arms)):
            result = measure(arm, cases, simulate)
            (path/f"{len(block)}-{arm}.json").write_text(json.dumps(result), encoding="utf8")
            block.append(result)
    stats = check(block, cfg, policy)
    if policy == "sensitive":
        raw = next(r["traces"][key(NOMINAL)] for r in block if r["arm"] == "exhaustive")
        stats["dense"] = dense([Frame(*f) for f in raw], cfg, rng)
    times = [{k: r[k] for k in ("arm", "runs", "wall", "cpu")} for r in block]
    return dict(name=path.name, policy=policy, times=times, **stats)
