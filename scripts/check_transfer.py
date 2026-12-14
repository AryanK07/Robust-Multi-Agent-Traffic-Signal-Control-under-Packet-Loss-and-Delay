"""Verify the two-controller study and export auditable outcomes and sensitivities."""

import argparse
import csv
import gzip
import io
import json
from pathlib import Path

from check_warm import effects, grouped, inventory, reference, require
from run_transfer import configuration
from run_warm import save
from traffic_control.atlas.study import NOMINAL, key
from traffic_control.atlas.warm import blocks, cases


def timer_log(raw, result, cfg):
    """Check every actual timer update and independently enforce single extensions."""
    writes = result["writes"]
    require([w[0] for w in writes] == [i for i, f in enumerate(raw) if f[-1]], "timer log coverage")
    for t, _, elapsed, nominal, before, after in writes:
        require(elapsed >= cfg["minimum_green"], "premature adjustment")
        if cfg["controller"] == "cut":
            require(before > 1 and after == 1 and raw[t][1] > 0, "invalid cut")
        else:
            require(elapsed+before == nominal and before == 1 and after == 1+cfg["extension_seconds"],
                    "invalid extension")
            require(all(not row[3] for row in raw[t+1:t+int(after)]), "extension lockout")


def summarize(cfg, table, altered):
    """Only use altered observations through the first different action for exposure counts."""
    rows, pivots = [], {}
    base = table[key(NOMINAL)]
    for c in cases(cfg):
        label = key(c)
        outcome = table[label]
        first = next((t for t, (a, b) in enumerate(zip(outcome["actions"], base["actions"], strict=True))
                      if a != b), None)
        observations = [(t, z, fresh) for t, z, fresh in altered[label] if first is None or t <= first]
        if first is not None:
            require(observations and observations[-1][0] == first, "divergence without altered count")
            _, received, fresh = observations[-1]
            pivot = pivots.setdefault(first, dict(tick=first, healthy_adjustment=int(base["actions"][first]),
                                                  fresh=fresh, received=set(), loss=0, delay=0))
            require(pivot["fresh"] == fresh, "different samples before divergence")
            pivot["received"].add(received)
            pivot["delay" if c.extra else "loss"] += 1
        rows.append(dict(case=label, delay=c.extra, first=first, eligible_changes=len(observations),
                         delta_queue=outcome["queue_seconds"]-base["queue_seconds"]))
    for row in pivots.values():
        row["received"] = " ".join(map(str, sorted(row["received"])))
    return rows, list(pivots.values())


def eligible_ticks(controller, name, raw):
    """Post hoc diagnostic on healthy ticks. Assume any nonnegative integer count."""
    for t, (a, b, _, eligible, fresh, changed) in enumerate(raw):
        if eligible:
            q = a-b
            yield dict(controller=controller, block=name, tick=t, served=a//2, opposed=b//2,
                       threshold=q, fresh=fresh, adjusted=changed,
                       count_sensitive=(q >= 0 if controller == "cut" else q > 0))


def audit(root):
    cfg = configuration()
    source = inventory(root, cfg, "transfer")
    totals, modes, decisions, case_rows, measurements = [], [], [], [], []
    eligibility = []
    for controller in cfg["controllers"]:
        settings = dict(cfg, controller=controller)
        for block in blocks(cfg):
            name = "-".join(map(str, block))
            labels = dict(controller=controller, block=name)
            altered, healthy = {}, {}

            def observe(c, raw, result, observations):
                timer_log(raw, result, settings)
                altered[key(c)] = observations
                if c == NOMINAL:
                    eligibility.extend(eligible_ticks(controller, name, raw))
                    healthy.update(eligible=sum(f[3] for f in raw), actions=len(result["writes"]),
                                   operating_actions=sum(w[0] >= cfg["prime"] for w in result["writes"]))

            table, signatures = reference(root/"reference"/controller/name, settings, observe=observe)
            owners, times = grouped(root/"grouped"/controller/name, settings, table, signatures)
            measurements.extend(dict(**labels, **r) for r in times)
            rows, pivots = summarize(settings, table, altered)
            decisions.extend(dict(**labels, **r) for r in pivots)
            totals.append(dict(**labels, **healthy, cases=len(rows), classes=len(signatures),
                               affected_windows=sum(bool(r["eligible_changes"]) for r in rows),
                               altered_ticks=sum(r["eligible_changes"] for r in rows),
                               changed=sum(r["first"] is not None for r in rows), pivots=len(pivots),
                               lower=sum(r["delta_queue"] < 0 for r in rows),
                               higher=sum(r["delta_queue"] > 0 for r in rows)))
            for d, result in zip(cfg["extra_ticks"], effects(name, settings, table), strict=True):
                sub = [r for r in rows if r["delay"] == d]
                modes.append(dict(controller=controller, **result,
                                  affected_windows=sum(bool(r["eligible_changes"]) for r in sub),
                                  altered_ticks=sum(r["eligible_changes"] for r in sub)))
            baseline = dict(case=key(NOMINAL), delay=0, first=None, eligible_changes=0, delta_queue=0)
            for row in [baseline, *rows]:
                label = row["case"]
                outcome = dict(table[label])
                outcome["writes"] = json.dumps(outcome["writes"], separators=(",", ":"))
                case_rows.append(dict(**labels, **row, representative=owners[label], **outcome))
    cells = {f"{c}-{city}": sum(b["changed"] for b in totals
                               if b["controller"] == c and b["block"].startswith(city+"-"))
             for c in cfg["controllers"] for city in cfg["networks"]}
    summary = dict(source=source, cases=len(case_rows), by_controller_and_city=cells,
                   sensitivity=all(cells.values()), distinct_classes=sum(r["classes"] for r in totals))
    return summary, dict(blocks=totals, modes=modes, decisions=decisions, cases=case_rows,
                         runs=measurements, eligibility=eligibility)


def render(summary, tables):
    blocks_data = tables["blocks"]
    windows = sum(r["cases"] for r in blocks_data)
    changed = sum(r["changed"] for r in blocks_data)
    lines = ["# Transfer across two signal decisions", "",
             "[Design](../TRANSFER_PROTOCOL.md) · [Verification](verification.json) · "
             "[By mode](modes.csv) · [Full case records](cases.csv.gz)", "",
             f"All {windows:,} interruptions and {len(blocks_data)} healthy references passed "
             f"the exhaustive audit. Each grouping method used {summary['distinct_classes']} "
             f"physical runs. {changed} windows changed an action at "
             f"{len(tables['decisions'])} distinct controller, block and first-tick combinations.",
             "", "The sensitivity criterion across both controllers and cities "
             f"{'passed' if summary['sensitivity'] else 'failed'}.", "",
             "## Healthy activity and interruption response", "",
             "Healthy writes count timer adjustments over the full controlled trace. After priming "
             "counts those from tick 30 forward. Exposed windows had an altered count on an "
             "eligible tick up to and including first divergence. Each row includes "
             f"{blocks_data[0]['cases']:,} interruption windows.", "",
             "|Rule|City, offset and seed|Healthy writes|After priming|Exposed|Changed|First ticks|Classes|",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in blocks_data:
        lines.append(f"|{r['controller']}|{r['block']}|{r['actions']}|{r['operating_actions']}|"
                     f"{r['affected_windows']}|{r['changed']}|{r['pivots']}|{r['classes']}|")
    lines.extend(["", "## Stopped-vehicle exposure", "",
                  "Counts and ranges compare each interruption with its own healthy reference. "
                  "Queue exposure is censored at the observation horizon.", "",
                  "|Rule|City, offset and seed|Mode|Eligible altered ticks across windows|Changed|Lower|Higher|Δ veh·s|",
                  "|---|---|---|---:|---:|---:|---:|---:|"])
    for r in tables["modes"]:
        lines.append(f"|{r['controller']}|{r['block']}|{r['mode']}|{r['altered_ticks']}|"
                     f"{r['changed']}|{r['lower']}|{r['higher']}|{r['min_delta']} to {r['max_delta']}|")
    lines.extend(["", "## First different action", "",
                  "Overlapping windows can share one decision. Healthy write 1 indicates the "
                  "healthy controller adjusted the timer and the interruption prevented it.", "",
                  "|Rule|Block|Tick|Healthy write|Fresh count|Received counts|Loss|Delay|",
                  "|---|---|---:|---:|---:|---|---:|---:|"])
    for r in tables["decisions"]:
        lines.append(f"|{r['controller']}|{r['block']}|{r['tick']}|{r['healthy_adjustment']}|"
                     f"{r['fresh']}|{r['received']}|{r['loss']}|{r['delay']}|")
    lines.extend(["", "Zero action changes imply one observed class. These cells only test "
                  "invariance. Repeated windows are dependent. One run per grouping method "
                  "does not establish timing superiority.", ""])
    return "\n".join(lines)


def export(root, output):
    summary, tables = audit(root)
    output.mkdir(exist_ok=False)
    save(output/"verification.json", summary)
    for label, rows in tables.items():
        if not rows:
            continue
        text = io.StringIO()
        writer = csv.DictWriter(text, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        payload = text.getvalue().encode()
        if label == "cases":
            (output/"cases.csv.gz").write_bytes(gzip.compress(payload, mtime=0))
        else:
            (output/f"{label}.csv").write_bytes(payload)
    report = render(summary, tables)
    (output/"report.md").write_text(report, encoding="utf8")
    # The full report is UTF-8. Keep stdout safe on legacy Windows consoles.
    print(f"Verified {summary['cases']} cases. Sensitivity passed = {summary['sensitivity']}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--export", type=Path, required=True)
    args = parser.parse_args()
    export(args.root, args.export)
