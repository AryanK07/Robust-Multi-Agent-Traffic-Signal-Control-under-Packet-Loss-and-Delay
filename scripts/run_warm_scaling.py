"""Measure compact interval computation on held-out longer healthy traces."""

from run_warm import run
from traffic_control.atlas.warm_compare import scaling


if __name__ == "__main__":
    run("scaling", scaling)
