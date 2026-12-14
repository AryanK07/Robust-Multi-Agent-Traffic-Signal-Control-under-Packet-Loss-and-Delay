"""Two conflicting signalized crossings and an independently scheduled channel."""

from collections import defaultdict
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import random
import subprocess
import xml.etree.ElementTree as ET

from traffic_control.environment.trip_metrics import read_trip_metrics
from .partition import Burst, Frame, request


def network(folder: Path):
    nodes = ET.Element("nodes")
    edges = ET.Element("edges")
    coords = dict(W=(-150, 0), X=(0, 0), Y=(90, 0), E=(240, 0),
                  A=(0, -150), B=(0, 150), C=(90, -150), D=(90, 150))
    for name, (x, y) in coords.items():
        ET.SubElement(nodes, "node", id=name, x=str(x), y=str(y),
                      type="traffic_light" if name in ("X", "Y") else "priority")
    for edge in ("WX", "XY", "YE", "AX", "XB", "CY", "YD"):
        ET.SubElement(edges, "edge", {"id": edge, "from": edge[0], "to": edge[1],
                                      "numLanes": "1", "speed": "13.9"})
    links = ET.Element("connections")
    for source, target in (("WX", "XY"), ("XY", "YE"), ("AX", "XB"), ("CY", "YD")):
        ET.SubElement(links, "connection", {"from": source, "to": target,
                                            "fromLane": "0", "toLane": "0"})
    for name, root in (("nodes", nodes), ("edges", edges), ("links", links)):
        ET.ElementTree(root).write(folder / (name + ".xml"))
    subprocess.run(["netconvert", "-n", "nodes.xml", "-e", "edges.xml", "-x", "links.xml",
                    "-o", "road.net.xml"], cwd=folder, check=True, stdout=subprocess.DEVNULL)


def demand(folder: Path, seed: int, periods: list, seconds: int) -> int:
    rng = random.Random(seed)
    routes = ET.Element("routes")
    ET.SubElement(routes, "vType", id="car", sigma="0", speedDev="0.08", length="5", minGap="2.5")
    vehicles = []
    for i, path in enumerate(("WX XY YE", "AX XB", "CY YD")):
        ET.SubElement(routes, "route", id=str(i), edges=path)
        for base in range(0, seconds, periods[i]):
            vehicles.append((base + rng.random()*min(seconds-base, periods[i]/2), i))
    for i, (t, route) in enumerate(sorted(vehicles)):
        ET.SubElement(routes, "vehicle", id=str(i), type="car", route=str(route), depart=f"{t:.3f}")
    ET.ElementTree(routes).write(folder / "traffic.rou.xml")
    return len(vehicles)


class Calendar:
    """Reference packet transport. No closed-form cache or interval logic."""
    def __init__(self, burst: Burst):
        self.burst = burst
        self.events = defaultdict(list)
        self.latest = (-1, 0)

    def step(self, t, sample):
        b = self.burst
        affected = b.start <= t < b.start + b.length
        if not affected or b.extra:
            self.events[t + (b.extra if affected else 0)].append((t, sample))
        self.latest = max([self.latest, *self.events.pop(t, [])])
        return self.latest


@dataclass
class Light:
    main_index: int
    main: bool = True
    since: int = 0
    deadline: int | None = None

    def advance(self, t):
        if self.deadline == t:
            self.main = not self.main
            self.since = t
            self.deadline = None

    def apply(self, t, want, config):
        if not want or self.deadline is not None or t < self.since + config["minimum_green"]:
            return False
        self.deadline = t + config["yellow"]
        return True

    def lamps(self):
        state = ["r", "r"]
        state[self.main_index if self.main else 1-self.main_index] = "G" if self.deadline is None else "y"
        return "".join(state)


def initial_light(tls, name, main, side):
    links = tls.getControlledLinks(name)
    incoming = [group[0][0] for group in links if len(group) == 1]
    if len(links) != 2 or sorted(incoming) != sorted([main, side]):
        raise ValueError("expected exactly two straight, opposing signal groups")
    return Light(incoming.index(main))


def simulate(folder: Path, path: Path, cfg, seed, count, burst, local=False):
    """One fresh physical rollout. Write both decision evidence and raw SUMO trips."""
    import libsumo as sim

    path.mkdir()
    if sim.isLoaded():
        raise RuntimeError("requires its own simulator process")
    trips = path / "trips.xml"
    sim.start(["sumo", "-n", str(folder.parent/"road.net.xml"), "-r", str(folder/"traffic.rou.xml"),
               "--seed", str(seed), "--step-length", "0.5", "--time-to-teleport", "-1",
               "--tripinfo-output", str(trips), "--tripinfo-output.write-unfinished", "true",
               "--no-step-log", "true", "--no-warnings", "false"])
    frames, physical, channel = [], [], Calendar(burst)
    events = []
    try:
        lights = {"X": initial_light(sim.trafficlight, "X", "WX_0", "AX_0"),
                  "Y": initial_light(sim.trafficlight, "Y", "XY_0", "CY_0")}
        x, y = lights.values()
        for t in range(cfg["horizon"]):
            for light in lights.values():
                light.advance(t)
            queues = [sim.edge.getLastStepHaltingNumber(k) for k in ("WX", "AX", "XY", "CY")]
            sample = sim.edge.getLastStepVehicleNumber("XY")
            generation, seen = (-1, 0) if local else channel.step(t, sample)
            inputs = (*queues[:2], x.main, x.deadline is None and t-x.since >= cfg["minimum_green"], sample)
            # Live comparator and actuator do not call the inverse decision function.
            diff = queues[0] - seen - queues[1]
            want = diff < 0 if x.main else diff > 0
            switched = x.apply(t, want, cfg)
            y_switch = y.apply(t, queues[2] < queues[3] if y.main else queues[2] > queues[3], cfg)
            frame = Frame(*inputs, switched)
            frames.append(frame)
            lamps = [light.lamps() for light in lights.values()]
            for name, state in zip(lights, lamps):
                sim.trafficlight.setRedYellowGreenState(name, state)
            physical.append([queues, sample, lamps, switched, y_switch])
            events.append([generation, seen, want, request(frame, sample)])
            for _ in range(2):
                sim.simulationStep()
                if sim.simulation.getCollidingVehiclesNumber() or sim.simulation.getStartingTeleportNumber():
                    raise RuntimeError(f"collision or teleport at {sim.simulation.getTime()}")
    finally:
        sim.close()
    metrics = read_trip_metrics(trips, count)
    if metrics["average_waiting_time"] is None:
        raise ValueError("no vehicles departed")
    # Compare vehicle-level records excluding XML headers, timestamps and file paths.
    vehicles = sorted(sorted(e.attrib.items()) for e in ET.parse(trips).getroot().findall("tripinfo"))
    digest = hashlib.sha256(json.dumps([physical, vehicles]).encode()).hexdigest()
    record = dict(case=asdict(burst), local=local, metrics=metrics, physical_sha256=digest,
                  frames=[asdict(f) for f in frames], traffic=physical, packets=events)
    (path/"trace.json").write_text(json.dumps(record, allow_nan=False), encoding="utf8")
    return frames, record
