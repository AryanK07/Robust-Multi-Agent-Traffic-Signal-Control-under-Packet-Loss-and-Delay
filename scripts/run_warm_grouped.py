"""Measure independently selected grouped rollouts after the reference pool exits."""

from run_warm import run
from traffic_control.atlas.warm_compare import timed


if __name__ == "__main__":
    run("grouped", timed)
