"""Run the isolated development census into a new results directory."""

import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import subprocess
import traceback

import yaml

from traffic_control.atlas.corridor import network
from traffic_control.atlas.study import accelerated, evaluate, report

ROOT = Path(__file__).resolve().parents[1]


def validate(cfg):
    for name in ("minimum_green", "yellow", "demand_seconds", "horizon", "max_length"):
        if type(cfg[name]) is not int or cfg[name] < 1:
            raise ValueError(name)
    for name in ("seeds", "starts", "extra_ticks"):
        items = cfg[name]
        if not items or len(items) != len(set(items)) or any(type(x) is not int or x < 0 for x in items):
            raise ValueError(name)
    if (max(cfg["starts"])+cfg["max_length"] > cfg["horizon"]
            or cfg["demand_seconds"] > cfg["horizon"] or not cfg["profiles"]):
        raise ValueError("invalid design horizon or profiles")
    for name, periods in cfg["profiles"].items():
        if not name.isalnum() or len(periods) != 3 or any(type(p) is not int or p < 1 for p in periods):
            raise ValueError("invalid demand profile")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT/"configs/outage_atlas.yaml")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--fast", action="store_true", help="use representatives only, without exhaustive validation")
    args = parser.parse_args()
    cfg = yaml.safe_load(args.config.read_bytes())
    validate(cfg)
    out = args.output.resolve()
    if out.parent != (ROOT/"results/outage_atlas").resolve():
        parser.error("choose a new direct subdirectory of results/outage_atlas")
    def git(*args):
        return subprocess.check_output(["git", *args], text=True, cwd=ROOT).strip()
    if git("status", "--porcelain", "--untracked-files=no"):
        parser.error("commit tracked source changes first")
    files = [*sorted((ROOT/"src/traffic_control/atlas").glob("*.py")), Path(__file__).resolve(),
             ROOT/"src/traffic_control/environment/trip_metrics.py"]
    manifest = dict(config=cfg, mode="fast" if args.fast else "validate",
                    git=git("rev-parse", "HEAD"), python=platform.python_version(),
                    platform=platform.platform(), libsumo=version("libsumo"), yaml=version("PyYAML"),
                    netconvert=subprocess.check_output(["netconvert", "--version"], text=True).splitlines()[0],
                    created=datetime.now(timezone.utc).isoformat(),
                    sha256={p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    out.mkdir(parents=True, exist_ok=False)
    try:
        (out/"manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
        network(out)
        blocks = []
        for name, periods in cfg["profiles"].items():
            for seed in cfg["seeds"]:
                path = out/f"{name}-{seed}"
                block = (accelerated(path, cfg, seed, periods) if args.fast else
                         evaluate(path, cfg, seed, periods, bool(len(blocks) % 2)))
                blocks.append(block)
                print(block["block"], block["grouped_runs"], "representatives", flush=True)
        if args.fast:
            result = dict(blocks=blocks, validation="representative simulations only")
            table = "# Grouped estimates only\n\nNo exhaustive validation performed in this run.\n"
        else:
            result, table = report(blocks)
        (out/"report.md").write_text(table, encoding="utf8")
        (out/"summary.json").write_text(json.dumps(result, indent=2), encoding="utf8")
        checksums = {p.relative_to(out).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in sorted(out.rglob("*")) if p.is_file()}
        (out/"sha256.json").write_text(json.dumps(checksums, indent=2), encoding="utf8")
        print(table)
    except Exception:
        (out/"failure.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise


if __name__ == "__main__":
    main()
