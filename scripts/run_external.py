"""Run the locked external pilot in a new directory, with no shared simulations."""

import argparse
from datetime import datetime, timezone
from functools import partial
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import random
import subprocess
import traceback

import yaml

from traffic_control.atlas.pilot import run_block
from traffic_control.atlas.public_network import inputs, simulate

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/"results/outage_atlas"
CONFIG = ROOT/"configs/atlas_external.yaml"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="download missing public inputs")
    parser.add_argument("--output", type=Path, help="new folder under results/outage_atlas")
    args = parser.parse_args()
    cfg = yaml.safe_load(CONFIG.read_bytes())
    root = DATA/"inputs-v1"
    inputs(root, cfg, args.fetch)
    print("Benchmark checksums verified", flush=True)
    if not args.output:
        return
    out = args.output.resolve()
    if out.parent != DATA.resolve() or git("status", "--porcelain", "--untracked-files=no"):
        parser.error("use a new direct child of results/outage_atlas and clean tracked sources")
    if version("libsumo") != "1.27.1":
        parser.error("install the pinned research dependencies")
    import libsumo
    sources = [CONFIG, Path(__file__).resolve(), *sorted((ROOT/"src/traffic_control/atlas").glob("*.py"))]
    manifest = dict(commit=git("rev-parse", "HEAD"), config=cfg, python=platform.python_version(),
                    platform=platform.platform(), created=datetime.now(timezone.utc).isoformat(),
                    versions={pkg: version(pkg) for pkg in ("libsumo", "sumolib", "traci", "PyYAML")},
                    sha256={p.relative_to(ROOT).as_posix(): sha(p) for p in sources})
    out.mkdir(exist_ok=False)
    try:
        (out/"manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
        rng = random.Random(cfg["shuffle_seed"])
        blocks = []
        for net in cfg["networks"]:
            plan = [(s, "sensitive") for s in cfg["seeds"]]
            plan.extend((cfg["seeds"][0], p) for p in ("local", "fixed"))
            for seed, policy in plan:
                folder = out/f"{net}-{seed}-{policy}"
                run = partial(simulate, libsumo, root/net, cfg, seed, policy)
                print("Checking", folder.name, flush=True)
                result = run_block(folder, cfg, policy, run, rng)
                blocks.append(result)
                (folder/"stats.json").write_text(json.dumps(result, indent=2), encoding="utf8")
                print(result["classes"], "classes verified", flush=True)
        (out/"summary.json").write_text(json.dumps(blocks, indent=2), encoding="utf8")
        digests = {p.relative_to(out).as_posix(): sha(p) for p in sorted(out.rglob("*.json"))}
        (out/"sha256.json").write_text(json.dumps(digests, indent=2), encoding="utf8")
    except Exception:
        (out/"failure.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise


if __name__ == "__main__":
    main()
