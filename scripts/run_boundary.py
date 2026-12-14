"""Collect a fresh extension census or time a fixed set of matching queries."""

import argparse
from dataclasses import astuple
from datetime import datetime, timezone
import gzip
from importlib.metadata import version
import json
from pathlib import Path
import platform
import random
from time import perf_counter, process_time
import traceback

import yaml

from run_warm import DATA, ROOT, git, save, sha
from traffic_control.atlas.boundary import make_inputs, trace_digest, workload
from traffic_control.atlas.fixed import expected, measure, schedule
from traffic_control.atlas.public_network import _observe
from traffic_control.atlas.ranges import METHODS
from traffic_control.atlas.study import NOMINAL, key
from traffic_control.atlas.warm import cases
from traffic_control.atlas.warm_compare import report

CONFIG = ROOT/"configs/atlas_boundary.yaml"
TRACES = CONFIG.parent/"atlas_traces"


def configuration():
    return yaml.safe_load(CONFIG.read_bytes())


def rollout(folder, cfg, profile, burst):
    import libsumo as sim

    horizon = cfg["prime"] + cfg["onsets"] + cfg["tail"]
    sim.start(["sumo", "-n", str(folder/"road.net.xml"), "-r", str(folder/f"{profile}.rou.xml"),
               "--seed", str(cfg["seed"]), "--no-step-log", "--time-to-teleport", "-1",
               "--step-length", "1"])
    try:
        return _observe(sim, dict(light=cfg["light"], begin=0), dict(cfg, horizon=horizon),
                        "sensitive", burst)
    except Exception as exc:
        raise RuntimeError(f"failed at {profile} {burst}") from exc
    finally:
        sim.close()


def physical(cfg, out):
    folder = out/"inputs"
    if make_inputs(folder, cfg) != cfg["xml_sha256"]:
        raise ValueError("fixture digest mismatch")
    rng = random.Random(cfg["shuffle_seed"])
    for name in cfg["profiles"]:
        ref, group = out/"reference"/name, out/"grouped"/name
        ref.mkdir(parents=True)
        group.mkdir(parents=True)
        with gzip.open(ref/"0.jsonl.gz", "xt", encoding="utf8") as stream:
            for c in [NOMINAL, *cases(cfg)]:
                trace, record = rollout(folder, cfg, name, c)
                row = dict(case=key(c), outcome=record, frames=[astuple(f) for f in trace])
                stream.write(json.dumps(row)+"\n")
        times = []
        for method in rng.sample(METHODS, len(METHODS)):
            cpu, wall = process_time(), perf_counter()
            data, traces = report(cfg, method, lambda c: rollout(folder, cfg, name, c))
            times.append(dict(arm=method, round=0, runs=len(traces),
                              wall=perf_counter()-wall, cpu=process_time()-cpu))
            with gzip.open(group/f"0-{method}.json.gz", "xt", encoding="utf8") as stream:
                stream.write(data)
            with gzip.open(group/f"0-{method}.frames.gz", "xt", encoding="utf8") as stream:
                json.dump({k: [astuple(f) for f in v] for k, v in traces.items()}, stream)
        save(group/"times.json", times)
        print(name, "collected", flush=True)


def inputs(cfg, name, cap):
    spec = cfg["scaling"]
    trace = workload(name, spec, TRACES)
    if trace_digest(trace) != cfg["trace_sha256"][name]:
        raise ValueError("trace digest mismatch")
    starts = range(spec["first_start"], spec["last_start"]+1)
    extras = cfg["extra_ticks"]
    return trace, starts, extras, expected(trace, starts, extras, cap)


def fixed(cfg, out):
    previous = None
    with (out/"measurements.jsonl").open("x", encoding="utf8") as stream:
        for row in schedule(cfg["scaling"]):
            block = row["trace"], row["cap"]
            if block != previous:
                trace, starts, extras, target = inputs(cfg, *block)
                previous = block
                print(*block, flush=True)
            result = measure(trace, starts, extras, row, target)
            stream.write(json.dumps(result)+"\n")
            stream.flush()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["physical", "fixed"])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    if out.parent != DATA.resolve() or git("status", "--porcelain", "--untracked-files=no"):
        parser.error("use clean tracked sources and a fresh directory under results/outage_atlas")
    if version("libsumo") != "1.27.1":
        parser.error("install the pinned research dependencies")
    cfg = configuration()
    sources = [CONFIG, *TRACES.glob("*.json"), *(ROOT/"scripts").glob("*boundary.py"),
               ROOT/"scripts/run_warm.py", ROOT/"scripts/run_external.py",
               *(ROOT/"src/traffic_control/atlas").glob("*.py")]
    out.mkdir(parents=True, exist_ok=False)
    try:
        save(out/"manifest.json", dict(mode=args.mode, commit=git("rev-parse", "HEAD"), config=cfg,
             system=platform.platform(), processor=platform.processor(), python=platform.python_version(),
             versions={p: version(p) for p in ("libsumo", "traci", "sumolib", "PyYAML")},
             created=datetime.now(timezone.utc).isoformat(),
             sources={p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(sources)}))
        start = perf_counter()
        (physical if args.mode == "physical" else fixed)(cfg, out)
        save(out/"elapsed.json", dict(wall=perf_counter()-start))
        save(out/"sha256.json", {p.relative_to(out).as_posix(): sha(p)
                                 for p in sorted(out.rglob("*")) if p.is_file()})
    except Exception:
        (out/"failure.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise


if __name__ == "__main__":
    main()
