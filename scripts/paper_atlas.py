"""Derive Phase 12 tables and figures from verified records without running SUMO."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal, ROUND_HALF_UP
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from check_boundary import audit
from plot_atlas_review import generate, rows
from review_atlas import DOCS, compare


def followup(actions, start, length):
    """Count recorded healthy decisions from the first unaffected generation."""
    if not 0 <= start < start+length <= len(actions):
        raise ValueError("burst outside observed horizon")
    return len(actions)-start-length


def analyze(path):
    blocks = defaultdict(dict)
    with gzip.open(path, "rt", encoding="utf8") as stream:
        for row in csv.DictReader(stream):
            group = row.get("controller", "cut"), row["block"]
            if row["case"] in blocks[group]:
                raise ValueError("duplicate case")
            blocks[group][row["case"]] = row
    result = []
    def by_offset(key):
        rule, block = key
        city, offset, seed = block.split("-")
        return rule, city, int(offset), int(seed)

    for rule, block in sorted(blocks, key=by_offset):
        records = blocks[rule, block]
        healthy = records["0-0-0"]["actions"]
        histories, pivots, tails = set(), set(), []
        changed = short_changed = 0
        for label, record in records.items():
            seq = record["actions"]
            histories.add(seq)
            if label == "0-0-0":
                continue
            start, length, _ = map(int, label.split("-"))
            tail = followup(seq, start, length)
            tails.append(tail)
            if len(seq) != len(healthy):
                raise ValueError("horizon mismatch")
            if seq != healthy:
                changed += 1
                short_changed += tail < 10
                pivots.add(next(t for t, (x, y) in enumerate(zip(seq, healthy)) if x != y))
        result.append(dict(rule=rule, block=block, horizon=len(healthy), windows=len(tails),
                           changed=changed, classes=len(histories), first_ticks=sorted(pivots),
                           followup_min=min(tails), followup_max=max(tails),
                           under_ten=sum(t < 10 for t in tails), changed_under_ten=short_changed))
    return result


def example(path):
    with gzip.open(path, "rt", encoding="utf8") as stream:
        records = {r["case"]: r for r in csv.DictReader(stream)
                   if r["block"] == "ingolstadt7-300-94101"}
    groups = []
    for n in range(11):
        r = records[f"105-{n}-0" if n else "0-0-0"]
        previous = groups[-1] if groups else None
        if previous and r["actions"] == previous["actions"]:
            if int(r["queue_seconds"]) != previous["queue"]:
                raise ValueError("inconsistent queue in matched class")
            previous["hi"] = n
        else:
            tick = None if not previous else next(
                t for t, (a, b) in enumerate(zip(previous["actions"], r["actions"], strict=True))
                if a != b)
            if tick is not None and tick != 105+n-1:
                raise ValueError("unexpected adjacent first difference")
            groups.append(dict(lo=n, hi=n, tick=tick, actions=r["actions"],
                               queue=int(r["queue_seconds"])))
    return [{k: v for k, v in g.items() if k != "actions"} for g in groups]


def pooled(path):
    sums = defaultdict(int)
    for r in rows(path):
        if r["unit"] == "ns" and r["trace"] in ("cologne3", "ingolstadt7"):
            sums[int(r["cap"]), r["method"]] += int(r["compact_median"])
    return [[cap, *[sums[cap, arm]/1e6 for arm in ("prefix", "atlas", "tree")]]
            for cap in sorted({k[0] for k in sums})]


def summarize(root, repeat):
    operating = root/"warm_v1/outcomes.csv.gz"
    duration = json.loads((root/"duration_check.json").read_bytes())
    cases = {}
    for key, path in (("warm", operating), ("transfer", root/"transfer_v1/cases.csv.gz")):
        blocks = analyze(path)
        cases[key] = dict(blocks=blocks, first_ticks=sum(len(b["first_ticks"]) for b in blocks),
                          **{k: sum(b[k] for b in blocks) for k in
                             ("windows", "changed", "classes", "under_ten", "changed_under_ten")},
                          **{k: duration[key][k] for k in
                             ("groups", "nonconstant_groups", "pairs", "unequal_pairs")})
    wall = json.loads((root/"warm_v1/verification.json").read_bytes())["runtime"]["pooled"]
    return dict(studies=cases, example=example(operating), operating_seconds=wall,
                fixed_ms=pooled(root/"boundary_v1/scaling.csv"),
                repeated_ms=pooled(repeat/"scaling.csv"))


def render(data):
    def lines(table):
        return "\n".join(" & ".join(str(x) for x in row) + r" \\" for row in table)

    result = {}
    for name, study in data["studies"].items():
        for field, value in study.items():
            if field != "blocks":
                result[name+field.replace("_", "")] = f"{value:,}"
    result["examples"] = lines([
        [str(g["lo"]) if g["lo"] == g["hi"] else f"{g['lo']}--{g['hi']}",
         g["tick"] if g["tick"] is not None else "---", g["queue"]] for g in data["example"]])
    result["blocks"] = lines([
        ["Operating" if name == "warm" else "Transfer", b["rule"],
         b["block"].split("-")[0].capitalize(), b["block"].split("-")[1],
         b["classes"], b["changed"], ", ".join(map(str, b["first_ticks"])) or "---"]
        for name, study in data["studies"].items() for b in study["blocks"]])
    costs = []
    for a, b in zip(data["fixed_ms"], data["repeated_ms"], strict=True):
        if a[0] != b[0]:
            raise ValueError("mismatched timing caps")
        costs.append([a[0], *[Decimal(str(v)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
                              for v in (*a[1:], *b[1:])]])
    result["costs"] = lines(costs)
    for arm, value in data["operating_seconds"].items():
        result["wall"+arm] = f"{value:.3f}"
    return "\n".join("\\newcommand{\\oa"+k+"}{"+v+"}" for k, v in result.items())+"\n"


def export(root, target):
    """Accept only equivalent study exports and the exact saved repeat."""
    files = ["duration_check.json", "warm_v1/outcomes.csv.gz", "warm_v1/verification.json",
             "warm_v1/effects.csv", "warm_v1/times.csv", "transfer_v1/cases.csv.gz",
             "transfer_v1/modes.csv", "boundary_v1/cases.csv", "boundary_v1/scaling.csv"]
    for name in files:
        compare(DOCS/name, root/name)
    archive = DOCS/"review_v1/clean_run.zip"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != (
            "70d1de177f588041619f2fbf4c2f72516ed086dede59418cd6d96219336f255c"):
        raise ValueError("unexpected repeat archive")
    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        with ZipFile(archive) as saved:
            saved.extractall(tmp)
        audit(tmp/"rc1_physical", tmp/"rc1_fixed", tmp/"checked")
        data = summarize(root, tmp/"checked")
    target.mkdir(exist_ok=False, parents=True)
    (target/"data.json").write_text(json.dumps(data, indent=2)+"\n", encoding="utf8")
    (target/"numbers.tex").write_text(render(data), encoding="utf8")
    generate(root, target/"figures", dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="verified review export root")
    parser.add_argument("output", type=Path, help="fresh directory for the manuscript assets")
    args = parser.parse_args()
    export(args.root, args.output)
