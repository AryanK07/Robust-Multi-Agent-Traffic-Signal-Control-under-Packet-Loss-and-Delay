"""Independent file and decision checks for the operating-interruption study."""

import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from math import isfinite
from pathlib import Path
from statistics import median

from run_warm import configuration, save, sha
from traffic_control.atlas.ranges import METHODS
from traffic_control.atlas.study import NOMINAL, key
from traffic_control.atlas.warm import blocks, cases, read_reference


def require(test, message):
    if not test:
        raise ValueError(message)


def read(path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf8") as f:
            return json.load(f)
    return json.loads(path.read_bytes())


def inventory(path, cfg, mode):
    hashes = read(path/"sha256.json")
    actual = {p.relative_to(path).as_posix(): sha(p) for p in path.rglob("*")
              if p.is_file() and p != path/"sha256.json"}
    manifest = read(path/"manifest.json")
    require(hashes == actual, f"invalid inventory {path}")
    require(manifest["mode"] == mode and manifest["config"] == cfg, f"wrong protocol {path}")
    return dict(manifest=manifest, files=len(actual), inventory=sha(path/"sha256.json"),
                wall=read(path/"elapsed.json")["wall"])


def verify_frames(raw, c, outcome, horizon, *, controller="cut"):
    """Use direct timestamp assignment to delivery slots, independent of Calendar."""
    require(len(raw) == horizon, "trace length")
    slots = [-1]*horizon
    for t in range(horizon):
        inside = c.start <= t < c.start+c.length
        if not inside or c.extra:
            arrival = t + (c.extra if inside else 0)
            if arrival < horizon:
                slots[arrival] = t  # iteration in generation order resolves ties
    latest, queues = -1, 0
    require(controller in ("cut", "extend"), "unknown comparison direction")
    actions, altered = [], []
    for t, (a, b, main, eligible, sample, switched) in enumerate(raw):
        latest = max(latest, slots[t])
        value = raw[latest][4] if latest >= 0 else 0
        require(main == (controller == "cut") and a % 2 == b % 2 == 0
                and min(a, b, sample) >= 0, "invalid observation")
        decision = a-b < value if controller == "cut" else a-b > value
        require(switched == (eligible and decision), f"decision at {t} in {c}")
        if eligible and value != sample:
            altered.append((t, value, sample))
        actions.append("1" if switched else "0")
        queues += a+b
    require(outcome["actions"] == "".join(actions), "recorded actions")
    require(2*outcome["queue_seconds"] == queues, "reported queue")
    return altered


def reference(path, cfg, *, observe=None):
    grid = {key(c): c for c in [NOMINAL, *cases(cfg)]}
    table, trajectories = {}, {}
    prime = None
    for row in read_reference(path):
        label, raw, outcome = row["case"], row["frames"], row["outcome"]
        require(label in grid and label not in table, f"unexpected case {label}")
        altered = verify_frames(raw, grid[label], outcome, cfg["prime"] + cfg["onsets"] + cfg["tail"],
                                controller=cfg.get("controller", "cut"))
        if observe is not None:
            observe(grid[label], raw, outcome, altered)
        if prime is None:
            prime = raw[:cfg["prime"]]
        require(raw[:cfg["prime"]] == prime, "unpaired prime")
        table[label] = outcome
        signature = outcome["actions"]
        digest = hash_frames(raw)
        require(trajectories.setdefault(signature, digest) == digest, "within-class observations")
    require(set(table) == set(grid), "missing cases")
    return table, trajectories


def hash_frames(raw):
    return hashlib.sha256(json.dumps(raw, separators=(",", ":")).encode()).hexdigest()


def check_bands(cfg, certificates, table):
    """Compare every band including zero with the complete action census."""
    nominal = table[key(NOMINAL)]["actions"]
    for rep, intervals in certificates.items():
        signature = table[rep]["actions"]
        expected = {}
        for s in range(cfg["prime"], cfg["prime"]+cfg["onsets"]):
            for d in cfg["extra_ticks"]:
                lengths = [0] if signature == nominal else []
                lengths.extend(n for n in range(1, cfg["max_length"]+1)
                               if table[f"{s}-{n}-{d}"]["actions"] == signature)
                if lengths:
                    require(len(lengths) == lengths[-1]-lengths[0]+1, "noncontiguous class")
                expected[f"{s}-{d}"] = [lengths[0], lengths[-1]] if lengths else None
        require(intervals == expected, "band discrepancy")


def verify_times(rows, repeats):
    require(Counter((r["arm"], r["round"]) for r in rows) ==
            Counter((a, i) for a in METHODS for i in range(repeats)), "round coverage")
    require(all(0 < r["wall"] < float("inf") and isfinite(r["cpu"]) and r["cpu"] >= 0
                for r in rows), "invalid times")


def grouped(folder, cfg, table, trajectories):
    times = read(folder/"times.json")
    verify_times(times, cfg["repeats"])
    owners = None
    for row in times:
        name = f"{row['round']}-{row['arm']}"
        data = read(folder/f"{name}.json.gz")
        frames = read(folder/f"{name}.frames.gz")
        require(data["table"] == table, f"wrong outcomes {folder} {name}")
        assignments = data["owners"]
        require(set(assignments) == set(table) and set(assignments.values()) ==
                set(frames) == set(data["certificates"]), "invalid assignments")
        require(len(trajectories) == len(frames) == row["runs"], "invalid class count")
        for k, rep in assignments.items():
            require(table[k] == table[rep], "false reuse")
        for rep, raw in frames.items():
            require(hash_frames(raw) == trajectories[table[rep]["actions"]], "representative trace")
        if owners is None:
            owners = assignments
        require(owners == assignments, "representative order")
        check_bands(cfg, data["certificates"], table)
    return owners, times


def pivots(name, cfg, table, raw):
    """Exploratory audit of distinct first decisions behind overlapping windows."""
    nominal = table[key(NOMINAL)]["actions"]
    groups = {}
    for c in cases(cfg):
        actions = table[key(c)]["actions"]
        if actions == nominal:
            continue
        t = next(i for i, (x, y) in enumerate(zip(nominal, actions)) if x != y)
        a, b, _, eligible, healthy, changed = raw[t]
        source = max(c.start-1, t-c.extra) if c.extra else c.start-1
        received = raw[source][4]
        require(eligible and source >= 0 and (received > a-b) != changed, "invalid divergence")
        group = groups.setdefault(t, dict(block=name, tick=t, served=a//2, opposed=b//2,
                                          threshold=a-b, fresh=healthy, healthy_cut=changed,
                                          loss=0, delay=0, received=set()))
        group["delay" if c.extra else "loss"] += 1
        group["received"].add(received)
    for row in groups.values():
        row["received"] = " ".join(map(str, sorted(row["received"])))
    return list(groups.values())


def effects(name, cfg, table):
    baseline = table[key(NOMINAL)]
    rows = []
    for mode in cfg["extra_ticks"]:
        delta, first = [], []
        for c in cases(cfg):
            if c.extra != mode:
                continue
            m = table[key(c)]
            delta.append(m["queue_seconds"]-baseline["queue_seconds"])
            if m["actions"] != baseline["actions"]:
                tick = next(i for i, (x, y) in enumerate(zip(m["actions"], baseline["actions"]))
                            if x != y)
                require(c.start <= tick < c.start+c.length, "first change outside burst")
                first.append(tick)
            else:
                require(m == baseline, "unexplained traffic difference")
        rows.append(dict(block=name, mode="loss" if not mode else f"delay-{mode}",
                         cases=len(delta), changed=len(first), distinct_first_ticks=len(set(first)),
                         healthy_queue=baseline["queue_seconds"], lower=sum(x < 0 for x in delta),
                         higher=sum(x > 0 for x in delta), min_delta=min(delta), max_delta=max(delta)))
    return rows


def scaling(root, cfg):
    rows = []
    spec = cfg["scaling"]
    for city in cfg["networks"]:
        data = read(root/f"{city}.json.gz")
        verify_frames(data["frames"], NOMINAL, data["outcome"], spec["horizon"])
        for limit in spec["limits"]:
            times = [r for r in data["rows"] if r["limit"] == limit]
            verify_times(times, spec["repeats"])
            rows.extend(dict(block=city, **r) for r in times)
            expected = {}
            raw = data["frames"]
            for s in range(cfg["prime"], len(raw)-limit+1):
                for d in cfg["extra_ticks"]:
                    end = limit
                    for t in range(s, s+limit):
                        a, b, _, eligible, _, switched = raw[t]
                        z = raw[t-d][4] if d and t-d >= s else raw[s-1][4]
                        if (eligible and a-b < z) != switched:
                            end = t-s
                            break
                    expected[f"{s}-{d}"] = [0, end]
            require(expected == data["bands"][str(limit)], "long-trace mismatch")
    return rows


def comparison(times, cities):
    totals = {}
    for city in cities:
        rows = [r for r in times if r["block"].split("-")[0] == city]
        totals[city] = {a: sum(median(r["wall"] for r in rows if r["arm"] == a and r["block"] == b)
                                for b in sorted({r["block"] for r in rows})) for a in METHODS}
    pool = {a: sum(t[a] for t in totals.values()) for a in METHODS}
    passed = all(pool["tree"] <= 0.9 * pool[a] and
                 all(t["tree"] < t[a] for t in totals.values()) for a in ("prefix", "atlas"))
    return dict(cities=totals, pooled=pool, passed=passed)


def audit(ref, groups, long_run):
    cfg = configuration()
    sources = {mode: inventory(path, cfg, mode) for mode, path in
               (("reference", ref), ("grouped", groups), ("scaling", long_run))}
    results, times, outcomes, decisions = [], [], [], []
    for block in blocks(cfg):
        name = "-".join(map(str, block))
        table, traces = reference(ref/name, cfg)
        owners, measurements = grouped(groups/name, cfg, table, traces)
        times.extend(dict(block=name, **r) for r in measurements)
        results.extend(effects(name, cfg, table))
        healthy = read(groups/name/"0-tree.frames.gz")[key(NOMINAL)]
        decisions.extend(pivots(name, cfg, table, healthy))
        for c in [NOMINAL, *cases(cfg)]:
            k = key(c)
            outcomes.append(dict(block=name, case=k, representative=owners[k], **table[k]))
    long_times = scaling(long_run, cfg)
    cities = list(cfg["networks"])
    sensitivity = all(any(r["block"].startswith(city+"-") and r["changed"] for r in results)
                      for city in cities)
    summary = dict(sources=sources, sensitivity=sensitivity, runtime=comparison(times, cities),
                   scaling={limit: comparison([r for r in long_times if r["limit"] == limit], cities)
                            for limit in cfg["scaling"]["limits"]})
    return summary, dict(effects=results, times=times, scaling=long_times, outcomes=outcomes,
                         decisions=decisions)


def report(summary, tables):
    methods = ("prefix", "atlas", "tree")
    effects_rows = tables["effects"]
    times = tables["times"]
    def timing(values):
        return "|".join(f"{values[m]:.5f}" for m in methods)

    def verdict(flag):
        return "passed" if flag else "failed"

    largest = max(summary["scaling"])
    changed = sum(r["changed"] for r in effects_rows)
    classes = sum(r["runs"] for r in times if r["round"] == 0 and r["arm"] == "tree")
    grid_size = sum(r["cases"] for r in effects_rows)
    lines = ["# Warm receiver results", "",
             "[Design](../WARM_PROTOCOL.md) · [Verification](verification.json) · "
             "[Traffic effects](effects.csv) · [Paired timings](times.csv) · [Scaling](scaling.csv)", "",
             f"All {grid_size:,} windows passed the action and outcome checks. "
             f"Each grouped method required {classes:,} representative runs for "
             f"{len(tables['outcomes']):,} cases including healthy references. "
             f"An interruption changed at least one timer adjustment in {changed:,} windows.", "",
             f"- Sensitivity in both cities {verdict(summary['sensitivity'])}.",
             f"- End-to-end runtime criterion {verdict(summary['runtime']['passed'])}.",
             f"- Compact matching criterion at {largest} seconds "
             f"{verdict(summary['scaling'][largest]['passed'])}.", "",
             "## Operating interruptions", "",
             "Rows compare each burst with the healthy run in that block. Lower and higher count "
             "strict changes in stopped-vehicle exposure. First ticks count distinct times of "
             "first action divergence. Many overlapping bursts can share a single decision.", "",
             "|City, offset and seed|Mode|Windows|Changed|First ticks|Lower|Higher|Δ veh·s range|",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in effects_rows:
        lines.append(f"|{r['block']}|{r['mode']}|{r['cases']}|{r['changed']}|"
                     f"{r['distinct_first_ticks']}|{r['lower']}|{r['higher']}|"
                     f"{r['min_delta']} to {r['max_delta']}|")
    lines += ["", "## Exploratory first-decision breakdown", "",
              "Count each block and first tick once across modes. On eligible ticks the receiver "
              "shortens green when the received count exceeds twice the difference between served "
              "and opposed queues. The last column lists all received counts observed at the "
              "first divergence. Ticks are relative to controller activation.", "",
              "|Block|Tick|Loss|Delay|Threshold|Fresh|Received under interruption|",
              "|---|---:|---:|---:|---:|---:|---|"]
    for r in tables["decisions"]:
        lines.append(f"|{r['block']}|{r['tick']}|{r['loss']}|{r['delay']}|"
                     f"{r['threshold']}|{r['fresh']}|{r['received']}|")
    lines += ["", "## End-to-end grouped cost", "",
              "Median seconds and full range over three sequential repetitions. Includes initialization, "
              "controlled simulation, mapping and JSON encoding. Disk writes are excluded.", "",
              "|Block|Runs per arm|Prefix|Pilot Atlas|Tree|", "|---|---:|---:|---:|---:|"]
    for block in sorted({r["block"] for r in times}):
        subset = [r for r in times if r["block"] == block]
        line = f"|{block}|{subset[0]['runs']}|"
        for m in methods:
            t = [r["wall"] for r in subset if r["arm"] == m]
            line += f"{median(t):.3f} ({min(t):.3f}–{max(t):.3f})|"
        lines.append(line)
    cost = summary["runtime"]
    lines += ["", "|Sum of block medians (s)|Prefix|Pilot Atlas|Tree|", "|---|---:|---:|---:|"]
    for city, row in {**cost["cities"], "Pooled": cost["pooled"]}.items():
        lines.append(f"|{city}|{timing(row)}|")
    lines += ["", "The four-worker exhaustive reference took "
              f"{summary['sources']['reference']['wall']:.2f} s including storage. "
              "The execution and reporting costs differ, so no serial speedup is inferred.", "",
              "## Compact matching on long healthy traces", "",
              "Median seconds across nine repeats per city, including preprocessing. "
              "No SUMO time or expanded map. Long impaired trajectories were not simulated.", "",
              "|Length cap (s)|City|Prefix|Pilot Atlas|Tree|", "|---:|---|---:|---:|---:|"]
    for limit, values in summary["scaling"].items():
        for city, row in values["cities"].items():
            lines.append(f"|{limit}|{city}|{timing(row)}|")
    lines += ["", "These nested windows are a finite census. Shared demand and timing repeats "
              "do not supply independent traffic days. The data cannot establish field safety, "
              "expected outage harm or general runtime superiority.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("reference", "grouped", "scaling"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--export", type=Path)
    args = parser.parse_args()
    summary, tables = audit(args.reference, args.grouped, args.scaling)
    print(json.dumps({k: v for k, v in summary.items() if k != "sources"}, indent=2))
    if args.export:
        args.export.mkdir(exist_ok=False)
        save(args.export/"verification.json", summary)
        (args.export/"report.md").write_text(report(summary, tables), encoding="utf8")
        for label, rows in tables.items():
            if not rows:
                continue
            with (args.export/f"{label}.csv").open("x", encoding="utf8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
        packed = gzip.compress((args.export/"outcomes.csv").read_bytes(), mtime=0)
        (args.export/"outcomes.csv.gz").write_bytes(packed)


if __name__ == "__main__":
    main()
