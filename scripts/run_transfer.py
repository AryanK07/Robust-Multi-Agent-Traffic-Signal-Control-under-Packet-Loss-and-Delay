"""Collect independent reference and representative runs for two controllers."""

from pathlib import Path

import yaml

from run_warm import CONFIG, ROOT, census, run
from traffic_control.atlas.warm_compare import timed

DESIGN = ROOT/"configs/atlas_transfer.yaml"


def configuration():
    cfg = yaml.safe_load(DESIGN.read_bytes())
    pinned = yaml.safe_load(CONFIG.read_bytes())
    cfg.update({k: pinned[k] for k in ("revision", "networks")})
    if (cfg["controllers"] != ["cut", "extend"] or cfg["extension_seconds"] <= 0
            or cfg["prime"] < 1 or cfg["tail"] < cfg["max_length"]):
        raise ValueError("invalid transfer study")
    return cfg


def collect(root, cfg, out):
    for name, method in (("reference", census), ("grouped", timed)):
        for controller in cfg["controllers"]:
            print(name, controller, flush=True)
            folder = out/name/controller
            folder.mkdir(parents=True)
            method(root, dict(cfg, controller=controller), folder)


if __name__ == "__main__":
    run("transfer", collect, settings=configuration(), extra_sources=(DESIGN, Path(__file__).resolve()))
