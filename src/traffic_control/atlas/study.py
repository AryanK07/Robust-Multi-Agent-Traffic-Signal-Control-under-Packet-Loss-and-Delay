"""Finite census with independent exhaustive and compressed arms."""

from collections import Counter
import hashlib
import json
from pathlib import Path
from time import perf_counter

from .corridor import demand, simulate
from .partition import Burst, cover

NOMINAL = Burst(0, 0, 0)


def grid(cfg):
    return [Burst(s, n, d) for s in cfg["starts"] for d in cfg["extra_ticks"]
            for n in range(1, cfg["max_length"] + 1)]


def key(case):
    return f"{case.start}-{case.length}-{case.extra}"


def accelerated(block: Path, cfg, seed, periods):
    """Run representatives only and expand their traffic outcomes to the requested grid."""
    block.mkdir()
    count = demand(block, seed, periods, cfg["demand_seconds"])
    records = {}

    def run(case):
        frames, records[case] = simulate(block, block/key(case), cfg, seed, count, case)
        return frames

    owners, certificates = cover(grid(cfg), run)
    reference = records[NOMINAL]["metrics"]
    rows = []
    for case, rep in sorted(owners.items()):
        record = records[rep]
        rows.append(dict(start=case.start, length=case.length, extra=case.extra,
                         representative=key(rep), physical_sha256=record["physical_sha256"],
                         delta_wait=record["metrics"]["average_waiting_time"]-reference["average_waiting_time"],
                         **record["metrics"]))
    bands = {key(rep): {f"{s}-{d}": band for (s, d), band in bounds.items()}
             for rep, bounds in certificates}
    for name, data in (("bands", bands), ("cases", rows)):
        (block/f"{name}.json").write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf8")
    return dict(block=block.name, windows=len(rows), grouped_runs=len(records), healthy=reference)


def evaluate(block: Path, cfg, seed, periods, reverse):
    block.mkdir()
    count = demand(block, seed, periods, cfg["demand_seconds"])
    cases = grid(cfg)
    raw = {}
    grouped = {}
    timing = {}
    _, local = simulate(block, block/"local", cfg, seed, count, NOMINAL, local=True)
    for arm in (["grouped", "direct"] if reverse else ["direct", "grouped"]):
        folder = block/arm
        folder.mkdir()
        begin = perf_counter()
        if arm == "direct":
            for case in [NOMINAL, *cases]:
                _, raw[case] = simulate(block, folder/key(case), cfg, seed, count, case)
        else:
            def run(case):
                frames, grouped[case] = simulate(block, folder/key(case), cfg, seed, count, case)
                return frames
            owners, certificates = cover(cases, run)
        timing[arm] = perf_counter() - begin

    # Validation is separate from both timed arms. The optimizer never reads raw.
    for rep, bands in certificates:
        target = grouped[rep]
        for case in [NOMINAL, *cases]:
            reference = raw[case]
            same_switches = all(a[-2:] == b[-2:] for a, b in
                                zip(target["traffic"], reference["traffic"], strict=True))
            if case == NOMINAL:
                predicted = rep == NOMINAL
            else:
                band = bands[case.start, case.extra]
                predicted = bool(band and band[0] <= case.length <= band[1])
            if predicted != same_switches or predicted != (owners.get(case, NOMINAL) == rep):
                raise RuntimeError(f"trace classification mismatch {block} {rep} {case}")
            if predicted and any(target[f] != reference[f] for f in ("physical_sha256", "metrics")):
                raise RuntimeError(f"traffic outcome mismatch {block} {rep} {case}")
    return summarize(block, count, raw, local, certificates, owners, timing, reverse)


def summarize(block, count, raw, local, certificates, owners, timing, reverse):
    base = raw[NOMINAL]
    rows = []
    by_window = set()
    for case, rep in sorted(owners.items()):
        r = raw[case]
        if rep != NOMINAL:
            by_window.add((case.start, case.extra, rep))
        def first_change(field, index):
            return next((t for t, (x, y) in enumerate(zip(base[field], r[field], strict=True))
                         if x[index] != y[index]), None)
        rows.append(dict(start=case.start, length=case.length, extra=case.extra,
                         representative=key(rep), first_request=first_change("packets", 2),
                         first_switch=first_change("traffic", 3),
                         delta_wait=r["metrics"]["average_waiting_time"]-base["metrics"]["average_waiting_time"],
                         **r["metrics"]))
    changed = [r for r in rows if r["first_switch"] is not None]
    counts = Counter("higher" if r["delta_wait"] > 1e-9 else "lower" if r["delta_wait"] < -1e-9
                     else "same" for r in rows)
    summary = dict(block=block.name, demand=count, direct_runs=len(raw), grouped_runs=len(certificates),
                   nominal_only_runs=1+len(changed), onset_only_runs=1+len(by_window),
                   seconds=timing, grouped_first=reverse, changed_switches=len(changed),
                   request_only=sum(r["first_request"] is not None and r["first_switch"] is None for r in rows),
                   wait_counts=dict(counts), worst_delta=max(r["delta_wait"] for r in rows),
                   best_delta=min(r["delta_wait"] for r in rows),
                   censored=sum(r["horizon_censored"] for r in rows),
                   local=local["metrics"], healthy=base["metrics"],
                   comparisons=len(certificates)*len(raw),
                   demand_sha256=hashlib.sha256((block/"traffic.rou.xml").read_bytes()).hexdigest())
    bands = {key(rep): {f"{s}-{d}": band for (s, d), band in bounds.items()}
             for rep, bounds in certificates}
    for name, data in (("bands", bands), ("cases", rows), ("summary", summary)):
        (block/f"{name}.json").write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf8")
    return summary


def report(blocks):
    fields = ("direct_runs", "grouped_runs", "nominal_only_runs", "onset_only_runs",
              "changed_switches", "request_only", "censored", "comparisons")
    totals = {f: sum(b[f] for b in blocks) for f in fields}
    for arm in ("direct", "grouped"):
        totals[arm+"_seconds"] = sum(b["seconds"][arm] for b in blocks)
    totals["wait_counts"] = dict(sum((Counter(b["wait_counts"]) for b in blocks), Counter()))
    lines = ["# Outage Atlas development census", "",
             "Calls include one healthy reference per arm. Timing includes raw output and excludes validation.",
             "Wait changes are seconds per departed vehicle against the same healthy pressure controller.",
             "Request only counts windows changing upstream requests without changing accepted switches.", "",
             "| Profile and seed | Direct | Nominal only | Per onset/mode | Grouped | Request only | Switch changed | Wait range | Unfinished cases |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for b in blocks:
        lines.append("| {block} | {direct_runs} | {nominal_only_runs} | {onset_only_runs} | {grouped_runs} | {request_only} | {changed_switches} | {best_delta:.3f} to {worst_delta:.3f} | {censored} |".format(**b))
    lines.extend(["", "All interval, execution and recorded traffic comparisons passed.", "",
                  "~~~json", json.dumps(totals, indent=2), "~~~", ""])
    return dict(blocks=blocks, totals=totals), "\n".join(lines)
