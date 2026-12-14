"""Generate review figures only from checked numerical records."""

import argparse
from collections import defaultdict
import csv
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

INK, TEAL, GOLD = "#183655", "#00786D", "#A04F12"
ARMS = {"prefix": ("Prefix replay", INK, "o"), "atlas": ("Pilot Atlas", GOLD, "s"),
        "tree": ("Tree", TEAL, "^")}


def rows(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def decisions(root):
    data = rows(root/"boundary_v1/cases.csv")
    lookup = {(r["profile"], r["case"]): int(r["grant"]) for r in data}
    if len(lookup) != len(data):
        raise ValueError("duplicate case")
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 5.6), width_ratios=(1, 1.3))
    fig.subplots_adjust(left=.1, bottom=.2, right=.96, top=.76, wspace=.61)
    fig.text(.045, .91, "Where interruptions change the controller decision", size=18, weight="bold")
    fig.text(.045, .85, "Designed crossing at left   /   Archived city windows at right", size=11)
    a.set_title("Falling count, four-tick delay", loc="left", pad=13)
    starts, lengths = list(range(6, 14)), list(range(9))
    matrix = [[lookup["falling", f"{s}-{n}-4" if n else "0-0-0"] for n in lengths]
              for s in starts]
    a.imshow(matrix, cmap=ListedColormap([GOLD, "#D9F0EB"]), vmin=0, vmax=1, aspect="auto")
    for i, row in enumerate(matrix):
        for j, grant in enumerate(row):
            a.text(j, i, "+" if grant else "–", ha="center", va="center",
                   color=TEAL if grant else "white", weight="bold")
    a.set(xticks=lengths, yticks=range(len(starts)), yticklabels=starts,
          ylabel="Start tick", xlabel="Interruption length (ticks)")
    a.text(0, -.28, "+  extension granted       –  withheld", transform=a.transAxes)
    b.set_title("Windows with a changed action", loc="left", pad=13)
    groups = defaultdict(list)
    for label, file in [("Operating", "warm_v1/effects.csv"), ("Transfer", "transfer_v1/modes.csv")]:
        for r in rows(root/file):
            city = r["block"].split("-")[0]
            groups[label, r.get("controller", "cut"), city].append(r)
    for i, ((study, rule, city), subset) in enumerate(groups.items()):
        count = sum(int(r["changed"]) for r in subset)
        total = sum(int(r["cases"]) for r in subset)
        b.barh(i, count, color=TEAL if study == "Operating" else INK, height=.55)
        b.text(count+6, i, f"{count} / {total:,}", va="center", size=9)
    b.set(yticks=range(len(groups)), yticklabels=[f"{s} · {r}\n{c}" for s, r, c in groups],
          xlabel="Overlapping windows, both fault modes")
    b.set_xlim(0, max(b.get_xlim()[1]*1.4, 1))
    b.invert_yaxis()
    b.tick_params(axis="y", labelsize=9, length=0)
    b.text(0, -.28, "Several windows can share one decision.", transform=b.transAxes)
    return fig


def timings(root):
    data = rows(root/"boundary_v1/scaling.csv")
    samples = defaultdict(list)
    for r in rows(root/"warm_v1/times.csv"):
        samples[r["arm"], r["block"]].append(float(r["wall"]))
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 5.4), width_ratios=(1.1, 1))
    fig.subplots_adjust(left=.09, bottom=.22, right=.97, top=.74, wspace=.45)
    fig.text(.045, .91, "Matching time and complete evaluation time", size=18, weight="bold")
    fig.text(.045, .85, "Different workloads and units   /   Each comparison sums medians", size=11)
    a.set_title("Fixed starts on two city traces", loc="left", pad=14)
    b.set_title("Six short operating blocks", loc="left", pad=14)
    for i, (arm, (title, color, marker)) in enumerate(ARMS.items()):
        costs = defaultdict(float)
        for r in data:
            if (r["unit"] == "ns" and r["method"] == arm and
                    r["trace"] in ("cologne3", "ingolstadt7")):
                costs[int(r["cap"])] += int(r["compact_median"])/1e6
        caps = sorted(costs)
        a.plot(range(len(caps)), [costs[k] for k in caps], color=color, marker=marker,
               linewidth=2.2, label=title)
        pooled = sum(median(v) for (method, _), v in samples.items() if method == arm)
        b.barh(i, pooled, color=color, height=.5)
        b.text(pooled*.98, i, f"{pooled:.3f} s", color="white", ha="right", va="center", weight="bold")
    a.set(xticks=range(len(caps)), xticklabels=caps, yscale="log",
          xlabel="Maximum duration (ticks)", ylabel="Build + match (ms, log scale)")
    a.legend(frameon=False, fontsize=9)
    b.set(yticks=range(len(ARMS)), yticklabels=[v[0] for v in ARMS.values()],
          xlabel="Simulation through JSON encoding (s)")
    b.invert_yaxis()
    for ax, axis in [(a, "y"), (b, "x")]:
        ax.set_axisbelow(True)
        ax.grid(axis=axis, alpha=.25)
    fig.text(.045, .035, "Left excludes simulation and expansion.   Right excludes disk writes.", size=10)
    return fig


def generate(root, target, *, dpi=150):
    target.mkdir(exist_ok=False, parents=True)
    with plt.rc_context({"text.color": INK, "axes.labelcolor": INK, "axes.titleweight": "bold",
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.spines.left": False, "axes.edgecolor": "#A7B3BC"}):
        for plot in (decisions, timings):
            fig = plot(root)
            fig.savefig(target/f"{plot.__name__}.png", dpi=dpi)
            plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="verified review export root")
    parser.add_argument("target", type=Path, help="new figure folder")
    args = parser.parse_args()
    generate(args.root, args.target)
