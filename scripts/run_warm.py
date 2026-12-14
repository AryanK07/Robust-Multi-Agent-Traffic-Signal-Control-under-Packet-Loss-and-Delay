"""Run the frozen warm study into a new, versioned output directory."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path
import platform
import traceback
from time import perf_counter

import yaml

from run_external import CONFIG, DATA, ROOT, git, sha
from traffic_control.atlas.public_network import inputs
from traffic_control.atlas.warm import blocks, cases, jobs, reference


def configuration():
    cfg = yaml.safe_load((ROOT/"configs/atlas_warm.yaml").read_bytes())
    pinned = yaml.safe_load(CONFIG.read_bytes())
    cfg.update({k: pinned[k] for k in ("revision", "networks")})
    return cfg


def census(root, cfg, out):
    with ProcessPoolExecutor(max_workers=cfg["workers"]) as pool:
        for b in blocks(cfg):
            start = perf_counter()
            n = sum(pool.map(reference, jobs(root, cfg, out, b)))
            if n != len(cases(cfg))+1:
                raise ValueError("incomplete reference")
            print(b, n, "verified resets", round(perf_counter()-start, 2), "seconds", flush=True)


def save(path, obj):
    with path.open("x", encoding="utf8") as stream:
        json.dump(obj, stream, indent=2, allow_nan=False)


def run(mode, perform, *, settings=None, extra_sources=()):
    parser = argparse.ArgumentParser(description=f"Run {mode} in a new output directory.")
    parser.add_argument("--output", type=Path, required=True)
    out = parser.parse_args().output.resolve()
    root = DATA/"inputs-v1"
    cfg = configuration() if settings is None else settings
    inputs(root, cfg)
    if out.parent != DATA.resolve() or git("status", "--porcelain", "--untracked-files=no"):
        parser.error("use clean tracked sources and a new directory directly under results/outage_atlas")
    if version("libsumo") != "1.27.1":
        parser.error("install the pinned research dependencies")
    sources = [CONFIG, ROOT/"configs/atlas_warm.yaml", ROOT/"scripts/run_external.py", *extra_sources,
               *sorted((ROOT/"scripts").glob("run_warm*.py")),
               *sorted((ROOT/"src/traffic_control/atlas").glob("*.py"))]
    out.mkdir(exist_ok=False)
    try:
        save(out/"manifest.json", dict(mode=mode, commit=git("rev-parse", "HEAD"), config=cfg,
             system=platform.platform(), python=platform.python_version(),
             versions={p: version(p) for p in ("libsumo", "traci", "sumolib", "PyYAML")},
             created=datetime.now(timezone.utc).isoformat(),
             sources={p.relative_to(ROOT).as_posix(): sha(p) for p in sources}))
        start = perf_counter()
        perform(root, cfg, out)
        save(out/"elapsed.json", dict(wall=perf_counter()-start))
        save(out/"sha256.json", {p.relative_to(out).as_posix(): sha(p)
                                 for p in sorted(out.rglob("*")) if p.is_file()})
    except Exception:
        (out/"failure.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise


if __name__ == "__main__":
    run("reference", census)
