"""Verify the two locked studies and write a new evidence directory."""

import argparse
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
from statistics import median

from check_duration import check_block
from check_transfer import timer_log
from check_warm import grouped, inventory, reference, require
from run_boundary import configuration, inputs, save, sha
from traffic_control.atlas.fixed import schedule
from traffic_control.atlas.ranges import METHODS
from traffic_control.atlas.study import NOMINAL, key
from traffic_control.atlas.warm import cases

LEVELS = {"falling": (2, 1), "tie": (2, 2), "rising": (2, 3), "inactive": (0, 3)}
STAGES = ("build", "match", "expand", "compact", "full")


def fixture(root, cfg, name):
    folder = root/"reference"/name
    t = cfg["first_green"]-1
    rows = {}
    ties = 0

    def observe(c, raw, outcome, altered):
        nonlocal ties
        timer_log(raw, outcome, cfg)
        a, b, _, eligible, fresh, grant = raw[t]
        require(eligible and (a-b, fresh) == LEVELS[name], "missed threshold fixture")
        require(all(f[4] > 0 for f in raw[cfg["prime"]-1:t]), "unprimed detector")
        require(all(w[0] == t and w[1] == 0 for w in outcome["writes"]), "unexpected write")
        inside = c.start <= t < c.start+c.length
        source = (max(c.start-1, t-c.extra) if c.extra else c.start-1) if inside else t
        received = raw[source][4]
        require(grant == (received < a-b), "deadline rule")
        require([(i, z, h) for i, z, h in altered if i == t] ==
                ([(t, received, fresh)] if received != fresh else []), "deadline delivery")
        tie = c.extra > 0 and c.start+c.length == t and c.length >= c.extra
        if tie and raw[t-c.extra][4] != fresh:
            require(received == fresh and grant == (fresh < a-b), "recovery tie")
            ties += 1
        rows[key(c)] = dict(profile=name, case=key(c), threshold=a-b, fresh=fresh,
                            received=received, grant=int(grant), recovery_tie=int(tie),
                            queue_seconds=outcome["queue_seconds"],
                            observed_sha256=outcome["observed_sha256"])

    table, trajectories = reference(folder, cfg, observe=observe)
    owners, _ = grouped(root/"grouped"/name, cfg, table, trajectories)
    require(ties > 0, "no informative tie")
    base = rows[key(NOMINAL)]
    counts = dict(loss=0, delay=0)
    for c in [NOMINAL, *cases(cfg)]:
        row = rows[key(c)]
        row["representative"] = owners[key(c)]
        row["delta_queue"] = row["queue_seconds"]-base["queue_seconds"]
        if row["grant"] != base["grant"]:
            counts["delay" if c.extra else "loss"] += 1
    active = name != "inactive"
    require(all((n > 0) == active for n in counts.values()), "missing or spurious switch")
    require(len(trajectories) == 1+int(active), "unexpected action classes")
    require(len({row["observed_sha256"] for row in rows.values()}) == len(trajectories),
            "physical class mismatch")
    return dict(cases=len(rows), classes=len(trajectories), distinct_ties=ties,
                changed=counts, durations=check_block(folder, cfg)), list(rows.values())


def validate_trial(row, planned, digest):
    require(all(row[k] == v for k, v in planned.items()), "trial schedule")
    require(row["digest"] == digest, "mask mismatch")
    require(all(type(row[k]) is int and row[k] > 0 for k in STAGES), "invalid readings")
    combine = max if row["unit"] == "bytes" else sum
    require(row["compact"] == combine([row["build"], row["match"]]) and
            row["full"] == combine([row["compact"], row["expand"]]), "invalid totals")


def scaling(root, cfg):
    spec = cfg["scaling"]
    groups = defaultdict(list)
    masks = {}
    with (root/"measurements.jsonl").open(encoding="utf8") as stream:
        for planned, line in zip(schedule(spec), stream, strict=True):
            block = planned["trace"], planned["cap"]
            if block not in masks:
                _, _, _, (_, dense) = inputs(cfg, *block)
                masks[block] = hashlib.sha256(dense).hexdigest()
            row = json.loads(line)
            validate_trial(row, planned, masks[block])
            groups[(*block, row["unit"], row["method"])].append(row)
    summaries = []
    for (name, cap, unit, method), rows in sorted(groups.items()):
        stats = dict(trace=name, cap=cap, unit=unit, method=method, n=len(rows))
        for stage in STAGES:
            values = [row[stage] for row in rows]
            for f in (min, median, max):
                stats[f"{stage}_{f.__name__}"] = f(values)
        summaries.append(stats)
    return summaries


def criterion(summaries):
    cities = ("cologne3", "ingolstadt7")
    times = {(r["trace"], r["method"]): r["compact_median"] for r in summaries
             if r["cap"] == 900 and r["unit"] == "ns"}
    totals = {m: sum(times[c, m] for c in cities) for m in METHODS}
    passed = all(10*totals["tree"] <= 9*totals[m] and
                 all(times[c, "tree"] < times[c, m] for c in cities) for m in ("prefix", "atlas"))
    return dict(summed_city_medians_ns=totals, passed=passed)


def write_csv(path, rows):
    with path.open("x", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def report(details, records, stats):
    lines = ["# Extension census", "",
             "|Profile|q|Fresh|Healthy grant|Changed loss|Changed delay|Classes|Unequal pairs / checked|",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, result in details.items():
        base = next(r for r in records if r["profile"] == name and r["case"] == key(NOMINAL))
        d, changes = result["durations"], result["changed"]
        lines.append(f"|{name}|{base['threshold']}|{base['fresh']}|{base['grant']}|"
                     f"{changes['loss']}|{changes['delay']}|{result['classes']}|"
                     f"{d['unequal_pairs']} / {d['pairs']}|")
    lines.extend(["", "## Fixed-onset matching", "",
                  "Median milliseconds per grid and peak traced Python KiB. "
                  "Each cell uses its own median. Compact includes build, full includes binary expansion. "
                  "See [all stage ranges](scaling.csv) for timing and allocation minima and maxima.", "",
                  "|Trace|Cap|Method|Build|Match|Compact|Expand|Full|Compact KiB|Full KiB|",
                  "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|"])
    peaks = {(r["trace"], r["cap"], r["method"]): r for r in stats if r["unit"] == "bytes"}
    for r in stats:
        if r["unit"] != "ns":
            continue
        name, cap, arm = r["trace"], r["cap"], r["method"]
        p = peaks[name, cap, arm]
        times = "|".join(f"{r[k+'_median']/1e6:.3f}" for k in
                         ("build", "match", "compact", "expand", "full"))
        lines.append(f"|{name}|{cap}|{arm}|{times}|{p['compact_median']/1024:.1f}|"
                     f"{p['full_median']/1024:.1f}|")
    return "\n".join(lines)+"\n"


def audit(physical, fixed, export):
    cfg = configuration()
    runs = {mode: inventory(path, cfg, mode) for mode, path in
            (("physical", physical), ("fixed", fixed))}
    a, b = (run["manifest"] for run in runs.values())
    require(a["commit"] == b["commit"] and a["sources"] == b["sources"], "mixed sources")
    require({p.name: sha(p) for p in (physical/"inputs").glob("*.xml")} == cfg["xml_sha256"],
            "fixture mismatch")
    profiles, records = {}, []
    for name in cfg["profiles"]:
        profiles[name], rows = fixture(physical, cfg, name)
        records.extend(rows)
    stats = scaling(fixed, cfg)
    summary = dict(commit=a["commit"], inventories={k: v["inventory"] for k, v in runs.items()},
                   profiles=profiles, criterion=criterion(stats))
    if export:
        export.mkdir(exist_ok=False)
        save(export/"audit.json", summary)
        write_csv(export/"cases.csv", records)
        write_csv(export/"scaling.csv", stats)
        (export/"report.md").write_bytes(report(profiles, records, stats).encode())
    print(len(records), "cases,", sum(p["classes"] for p in profiles.values()),
          "classes,", sum(p["durations"]["pairs"] for p in profiles.values()), "pairs,",
          sum(r["n"] for r in stats), "trials", summary["criterion"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("physical", type=Path)
    parser.add_argument("fixed", type=Path)
    parser.add_argument("--export", type=Path)
    args = parser.parse_args()
    audit(args.physical, args.fixed, args.export)
