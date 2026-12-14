"""Re-audit the pilot from disk and generate shareable tables without simulator inputs."""

import argparse
from collections import Counter
import csv
import hashlib
from io import StringIO
import json
from math import isfinite
from pathlib import Path
from statistics import median

import yaml

from traffic_control.atlas.corridor import Calendar
from traffic_control.atlas.indexed import ARMS
from traffic_control.atlas.partition import Burst, Frame
from traffic_control.atlas.pilot import check
from traffic_control.atlas.study import NOMINAL, grid, key


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def require(condition, what):
    if not condition:
        raise ValueError(f"invalid pilot record {what}")


def reached(raw, case):
    """Replay packet deliveries directly on an observed trajectory, without interval code."""
    calendar = Calendar(case)
    for t, row in enumerate(raw):
        f = Frame(*row)
        _, count = calendar.step(t, f.sample)
        if (f.eligible and f.main_queue - count < f.side_queue) != f.switched:
            return False
    return True


def opportunities(raw, cases):
    """Post hoc first-divergence diagnostic. Never extrapolate beyond the first change."""
    changed = permitted = decisions = 0
    for c in cases:
        calendar = Calendar(c)
        seen = legal = False
        for t, row in enumerate(raw):
            f = Frame(*row)
            _, held = calendar.step(t, f.sample)
            seen |= held != f.sample
            legal |= held != f.sample and f.eligible
            if (f.eligible and f.main_queue - held < f.side_queue) != f.switched:
                decisions += 1
                break
        changed += seen
        permitted += legal
    return dict(windows=len(cases), differing_input=changed, during_eligibility=permitted,
                first_divergence=decisions)


def inspect_arm(result, cfg, policy, cases):
    for name, raw in result["traces"].items():
        record = result["table"][name]
        require(len(raw) == cfg["horizon"], name)
        require(all(row[2] and (policy == "sensitive" or row[4] == 0)
                    and (policy != "fixed" or not row[3]) for row in raw), name)
        require(record["queue_seconds"] * 2 == sum(row[0]+row[1] for row in raw), name)
        require(record["actions"] == "".join(str(int(row[-1])) for row in raw), name)
        require(reached(raw, Burst(*map(int, name.split("-")))), name)
        if result["arm"] == "atlas":
            for c in cases:
                same = result["table"][key(c)]["actions"] == record["actions"]
                require(same == reached(raw, c), (name, c))
                label = f"{c.start}-{c.extra}"
                if label in result["bounds"][name]:
                    band = result["bounds"][name][label]
                    if band and band[0] <= c.length <= band[1]:
                        require(same, (name, c))
    if result["arm"] == "exhaustive":
        require(all(k == v for k, v in result["owners"].items()), "exhaustive census")
    for k, rep in result["owners"].items():
        if k == rep or result["arm"] == "replay":
            continue
        s, length, d = k.split("-")
        band = result["bounds"][rep][f"{s}-{d}"]
        require(band and band[0] <= int(length) <= band[1], (k, rep))


def audit(root):
    inventory = read(root/"sha256.json")
    hashes = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in root.rglob("*") if p.is_file() and p != root/"sha256.json"}
    require(hashes == inventory, "inventory")
    manifest = read(root/"manifest.json")
    cfg = manifest["config"]
    config = Path(__file__).resolve().parents[1]/"configs/atlas_external.yaml"
    require(cfg == yaml.safe_load(config.read_bytes()), "protocol")
    cases = grid(cfg)
    blocks = read(root/"summary.json")
    plan = [f"{n}-{s}-{p}" for n in cfg["networks"] for p in ("sensitive", "local", "fixed")
            for s in (cfg["seeds"] if p == "sensitive" else cfg["seeds"][:1])]
    require([b["name"] for b in blocks] == plan, "block plan")
    exported, diagnostic = [], []
    for b in blocks:
        path = root/b["name"]
        require(read(path/"stats.json") == b and path.name.endswith("-"+b["policy"]), path)
        runs = [read(p) for p in sorted(path.glob("*-*.json"), key=lambda p: int(p.name.split("-")[0]))]
        expected = Counter(ARMS)
        if b["policy"] == "sensitive":
            expected.update(["atlas", "replay"]*(cfg["timing_rounds"]-1))
            dense = b["dense"]
            require(Counter(t["arm"] for t in dense["timings"]) ==
                    Counter(["atlas", "replay"]*cfg["dense_rounds"]), "dense timing")
        require(Counter(r["arm"] for r in runs) == expected, path)
        require(len(runs) == len(b["times"]), path)
        for r, timing in zip(runs, b["times"], strict=True):
            require(all(r[k] == timing[k] for k in ("arm", "runs", "wall", "cpu")), path)
            require(isfinite(r["wall"]) and r["wall"] > 0 and r["cpu"] >= 0, path)
            inspect_arm(r, cfg, b["policy"], cases)
        stats = check(runs, cfg, b["policy"])
        require(all(b[k] == v for k, v in stats.items()), path)
        census = next(r for r in runs if r["arm"] == "exhaustive")
        atlas = next(r for r in runs if r["arm"] == "atlas")
        if b["policy"] == "sensitive":
            raw = census["traces"][key(NOMINAL)]
            result = opportunities(raw, cases)
            require(result["first_divergence"] == b["changed"], "first divergence")
            positive = [c for c in cases if c.start > 0]
            extra = grid(dict(cfg, starts=[t for t in range(1, cfg["horizon"]-cfg["max_length"]+1)
                                           if t not in cfg["starts"]]))
            diagnostic.append(dict(block=b["name"], **result,
                                   scheduled_positive_starts=opportunities(raw, positive)["first_divergence"],
                                   unsampled_windows=len(extra),
                                   predicted_changes=opportunities(raw, extra)["first_divergence"]))
        for case in [NOMINAL, *cases]:
            m = census["table"][key(case)]
            exported.append(dict(block=b["name"], case=key(case), owner=atlas["owners"][key(case)],
                                 delta_queue=m["queue_seconds"]-b["healthy_queue"], **m))
    return manifest, blocks, exported, len(hashes), diagnostic


def aggregate(blocks, arm, metric):
    return sum(median(t[metric] for t in b["times"] if t["arm"] == arm) for b in blocks)


def summary(blocks, cfg):
    groups = {n: [b for b in blocks if b["policy"] == "sensitive" and b["name"].startswith(n+"-")]
              for n in cfg["networks"]}
    groups["pooled"] = [b for b in blocks if b["policy"] == "sensitive"]
    rows = []
    for name, members in groups.items():
        for arm in ARMS:
            rows.append(dict(network=name, arm=arm,
                             **{k: aggregate(members, arm, k) for k in ("runs", "wall", "cpu")}))
    pooled = groups["pooled"]
    def fastest(bs):
        return min(aggregate(bs, arm, "wall") for arm in ARMS if arm != "atlas")
    useful = (all(sum(b["changed"] for b in bs) > 0 for bs in groups.values())
              and aggregate(pooled, "atlas", "runs") < aggregate(pooled, "nominal", "runs"))
    timing = (aggregate(pooled, "atlas", "wall") <= 0.90 * fastest(pooled)
              and all(aggregate(bs, "atlas", "wall") < fastest(bs) for bs in groups.values()))
    return rows, useful, timing


def table(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def report(blocks, rows, cfg, useful, timing):
    """Format the frozen endpoints straight from the checked case files."""
    sensitive = [b for b in blocks if b["policy"] == "sensitive"]
    n = len(grid(cfg))
    pool = {r["arm"]: r for r in rows if r["network"] == "pooled"}
    fastest = min((r for a, r in pool.items() if a != "atlas"), key=lambda r: r["wall"])
    ratio = pool["atlas"]["wall"]/fastest["wall"]
    lines = ["# Public network pilot", "",
             "[Frozen design](../EXTERNAL_PROTOCOL.md) · [Cases](cases.csv) · "
             "[Timings and provenance](pilot.json) · [Cost table](cost.csv)", "",
             f"All {len(blocks)*n:,} interruptions and {len(blocks)} healthy references passed "
             "the exhaustive checks. The two negative controls used one seed per network. "
             f"The main comparison covers {len(sensitive)*n} interruptions.", "",
             f"- The utility criterion {'passed' if useful else 'failed'}. "
             f"The runtime criterion {'passed' if timing else 'failed'}.",
             f"- Atlas took {ratio:.3f} times the pooled wall time of the fastest alternative "
             f"({fastest['arm']}). The predeclared cutoff was 0.900 plus lower time in each city.",
             "- Both cross-onset methods target exactly the same action classes. "
             "Their simulation counts should agree.", "",
             "## Cost by network, excluding controls", "",
             "Times are sums of within-block medians in seconds. Each count includes one healthy "
             "simulation per block. Repeats for Atlas and replay measure host variation.", "",
             "|Network|Method|Runs|Wall (s)|CPU (s)|", "|---|---|---:|---:|---:|"]
    for r in rows:
        lines.append(f"|{r['network']}|{r['arm']}|{r['runs']:g}|{r['wall']:.4f}|{r['cpu']:.4f}|")
    lines.extend(["", "## Action and queue effects", "",
                  "Each row compares interruption windows with that block's healthy reference. "
                  "Queue exposure sums stopped incoming vehicles over observed seconds. Lower "
                  "and higher count strict changes. The range includes unchanged windows.", "",
                  "|Block|Classes|Action changed|Healthy veh·s|Lower|Higher|Δ range (veh·s)|",
                  "|---|---:|---:|---:|---:|---:|---:|"])
    for b in blocks:
        lines.append(f"|{b['name']}|{b['classes']}|{b['changed']}|{b['healthy_queue']}|"
                     f"{b['lower']}|{b['higher']}|{b['min_delta']} to {b['max_delta']}|")
    lines.extend(["", "## Matching alone", "",
                  "Healthy traces only. Median milliseconds per block for expanded membership "
                  "on the denser diagnostic grid. This excludes SUMO and does not validate "
                  "physical outcomes for the additional cases.", "",
                  "|Block|Cases|Replay (ms)|Atlas (ms)|Replay / Atlas|", "|---|---:|---:|---:|---:|"])
    for b in sensitive:
        dense = b["dense"]
        replay, atlas = [1000*median(t["wall"] for t in dense["timings"] if t["arm"] == arm)
                         for arm in ("replay", "atlas")]
        lines.append(f"|{b['name']}|{dense['cases']}|{replay:.3f}|{atlas:.3f}|{replay/atlas:.2f}|")
    lines.extend(["", "## Interpretation limits", "",
                  "One receiver per network, one aggregate message, shared demand files, short "
                  "horizons and one machine. The observation window ends before all vehicles clear. "
                  "Ingolstadt has a background green conflict warning. No inference on field safety, "
                  "traffic benefit or independent-day variability. In cases.csv read case, owner and "
                  "actions as text. Cases use start-length-extra, where extra zero denotes loss "
                  "except for the all-zero healthy reference.", "",
                  "See the [exploratory diagnostic](diagnostic.csv) and "
                  "[interpretation](../PUBLIC_FINDINGS.md) for the effect of start time.", ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--export", type=Path, help="new folder only")
    args = parser.parse_args()
    manifest, blocks, outcomes, count, diagnostic = audit(args.root)
    rows, useful, timing = summary(blocks, manifest["config"])
    print(count, "files verified", len(outcomes), "case rows", "utility", useful, "runtime", timing)
    print(table(rows))
    if args.export:
        args.export.mkdir(exist_ok=False)
        markdown = report(blocks, rows, manifest["config"], useful, timing)
        (args.export/"report.md").write_text(markdown, encoding="utf8")
        for name, data in (("cases", outcomes), ("cost", rows), ("diagnostic", diagnostic)):
            (args.export/f"{name}.csv").write_text(table(data), encoding="utf8", newline="")
        data = dict(manifest=manifest, blocks=blocks, useful=useful, runtime=timing,
                    inventory_sha256=hashlib.sha256((args.root/"sha256.json").read_bytes()).hexdigest())
        (args.export/"pilot.json").write_text(json.dumps(data, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
