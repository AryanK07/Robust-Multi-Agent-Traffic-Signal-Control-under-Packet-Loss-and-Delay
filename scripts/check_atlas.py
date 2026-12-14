"""Check raw output inventories and compare independent fast and exhaustive studies."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from traffic_control.atlas.study import grid, key
from traffic_control.environment.trip_metrics import read_trip_metrics


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def require(value, context):
    if not value:
        raise ValueError(f"atlas mismatch: {context}")


def check_tree(folder):
    inventory = read(folder/"sha256.json")
    actual = {p.relative_to(folder).as_posix() for p in folder.rglob("*")
              if p.is_file() and p != folder/"sha256.json"}
    require(actual == set(inventory), folder)
    for name, digest in inventory.items():
        require(hashlib.sha256((folder/name).read_bytes()).hexdigest() == digest, name)
    return len(actual)


def check(direct, fast):
    files = [check_tree(folder) for folder in (direct, fast)]
    a, b = (read(folder/"manifest.json") for folder in (direct, fast))
    require(a.get("mode", "validate") == "validate" and b["mode"] == "fast", "modes")
    cfg = a["config"]
    require(cfg == b["config"] and a["libsumo"] == b["libsumo"], "configuration")
    outcomes = []
    for name in cfg["profiles"]:
        for seed in cfg["seeds"]:
            block = f"{name}-{seed}"
            left, right = direct/block, fast/block
            require((left/"traffic.rou.xml").read_bytes() == (right/"traffic.rou.xml").read_bytes(), block)
            count = len(ET.parse(left/"traffic.rou.xml").findall("vehicle"))
            rows = read(right/"cases.json")
            observed = {(r["start"], r["length"], r["extra"]): r for r in rows}
            require(len(rows) == len(observed) == len(grid(cfg)), block)
            base = read_trip_metrics(left/"direct/0-0-0/trips.xml", count)
            for case in grid(cfg):
                row = observed[case.start, case.length, case.extra]
                path = left/"direct"/key(case)
                metrics = read_trip_metrics(path/"trips.xml", count)
                require(all(row[k] == v for k, v in metrics.items()), path)
                require(row["delta_wait"] == metrics["average_waiting_time"] - base["average_waiting_time"], path)
                rep = right/row["representative"]
                require(rep.resolve().parent == right.resolve(), "representative path")
                require(read(rep/"trace.json")["physical_sha256"] == row["physical_sha256"]
                        == read(path/"trace.json")["physical_sha256"], path)
                outcomes.append([name, seed, case.start, case.extra, case.length, row["delta_wait"],
                                 row["completed_trips"], count, row["representative"]])
    return dict(sources=[a["git"], b["git"]], files_checked=files, matched=len(outcomes),
                columns=["profile", "seed", "onset", "added_delay_zero_means_loss", "duration",
                         "wait_change_s", "completed", "expected", "representative"], outcomes=outcomes)


def plot(result, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    rows = result["outcomes"]
    blocks = sorted(set((r[0], r[1]) for r in rows))
    modes = sorted(set(r[3] for r in rows))
    starts = sorted(set(r[2] for r in rows))
    lengths = sorted(set(r[4] for r in rows))
    fig, axes = plt.subplots(len(blocks), len(modes), squeeze=False,
                             figsize=(4.7*len(modes)+1.6, 1.5*len(blocks)+1.4), layout="constrained")
    scale = max(abs(r[5]) for r in rows) or 1
    values = {tuple(r[:5]): r[5] for r in rows}
    for i, (name, seed) in enumerate(blocks):
        for j, d in enumerate(modes):
            ax = axes[i, j]
            data = np.array([[values[name, seed, s, d, n] for n in lengths] for s in starts])
            mesh = ax.imshow(data, cmap="RdBu_r", vmin=-scale, vmax=scale, aspect="auto", interpolation="nearest")
            ax.set(xticks=range(len(lengths)), xticklabels=lengths, yticks=range(len(starts)), yticklabels=starts)
            ax.tick_params(labelsize=8, length=0)
            if i == 0:
                ax.set_title("Dropped packets" if not d else f"Packets delayed by {d} s")
            if j == 0:
                ax.set_ylabel(f"{name}\n{seed}", rotation=0, ha="right", va="center", labelpad=10)
    fig.suptitle("Change in waiting per departed vehicle vs uninterrupted control\n"
                 "Rows within panels show burst onset (s). Red indicates longer waiting.", fontsize=12)
    fig.supxlabel("Burst duration (s)", fontsize=11)
    fig.colorbar(mesh, ax=axes, label="Change in waiting (s/vehicle)", shrink=.7)
    fig.savefig(target, dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("direct", type=Path)
    parser.add_argument("fast", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = check(args.direct, args.fast)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/"verified.json").write_text(json.dumps(result, allow_nan=False)+"\n", encoding="utf8")
    plot(result, args.output/"waiting.png")
    print({k: v for k, v in result.items() if k != "outcomes"})
