"""Post hoc check of the longest-burst result on archived exhaustive rollouts."""

import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path

from check_warm import inventory, reference, require
from run_transfer import configuration as transfer_config
from run_warm import configuration as warm_config, save
from traffic_control.atlas.duration import duration_cuts
from traffic_control.atlas.partition import Burst, Frame
from traffic_control.atlas.study import NOMINAL, key
from traffic_control.atlas.warm import blocks


def check_pairs(cuts, sequences, start):
    """Compare all duration pairs, including equal sequences and nonadjacent lengths."""
    require(len(set(sequences)) == len(cuts)+1, "wrong number of duration classes")
    n = different = 0
    for a, b in combinations(range(len(sequences)), 2):
        predicted = next((start+k for k in cuts if a <= k < b), None)
        actual = next((t for t, (x, y) in enumerate(zip(sequences[a], sequences[b], strict=True))
                       if x != y), None)
        require(predicted == actual, f"incorrect first divergence on lengths {a} and {b}")
        n += 1
        different += actual is not None
    return n, different


def check_block(folder, cfg):
    size = cfg["max_length"]
    witnesses = {}

    def observe(c, raw, outcome, altered):
        if c.length == size:
            witnesses[c.start, c.extra] = duration_cuts([Frame(*row) for row in raw], c)

    table, _ = reference(folder, cfg, observe=observe)
    counts = Counter()
    pairs = differences = 0
    require(len(witnesses) == cfg["onsets"]*len(cfg["extra_ticks"]), "missing witnesses")
    for (s, d), cuts in sorted(witnesses.items()):
        seqs = [table[key(NOMINAL)]["actions"]]
        seqs.extend(table[key(Burst(s, length, d))]["actions"] for length in range(1, size+1))
        checked, changed = check_pairs(cuts, seqs, s)
        pairs += checked
        differences += changed
        counts[len(cuts)] += 1
    return dict(groups=len(witnesses), pairs=pairs, unequal_pairs=differences,
                groups_by_cut_count=dict(sorted(counts.items())),
                nonempty_cuts={f"{s}-{d}": list(cuts)
                               for (s, d), cuts in sorted(witnesses.items()) if cuts})


def audit(root, mode, cfg):
    record = inventory(root, cfg, mode)
    output = {}
    for rule in cfg.get("controllers", ["cut"]):
        base = root if mode == "reference" else root/"reference"/rule
        for b in blocks(cfg):
            name = "-".join(map(str, b))
            output[f"{rule}-{name}"] = check_block(base/name, dict(cfg, controller=rule))
    return dict(source_commit=record["manifest"]["commit"], inventory_sha256=record["inventory"],
                groups=sum(b["groups"] for b in output.values()),
                nonconstant_groups=sum(len(b["nonempty_cuts"]) for b in output.values()),
                pairs=sum(b["pairs"] for b in output.values()),
                unequal_pairs=sum(b["unequal_pairs"] for b in output.values()), blocks=output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("warm", type=Path)
    parser.add_argument("transfer", type=Path)
    parser.add_argument("--export", type=Path, help="write a new JSON file, never overwrite")
    args = parser.parse_args()
    data = dict(warm=audit(args.warm, "reference", warm_config()),
                transfer=audit(args.transfer, "transfer", transfer_config()))
    for name, study in data.items():
        print(name, {k: v for k, v in study.items() if isinstance(v, int)})
    if args.export:
        save(args.export, data)


if __name__ == "__main__":
    main()
