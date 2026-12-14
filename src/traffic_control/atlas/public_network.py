"""Adapter for the two pinned public networks in the external pilot."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

from .corridor import Calendar
from .partition import Frame, request


def inputs(root: Path, cfg, fetch=False):
    """Verify original benchmark bytes before SUMO reads any files."""
    base = f"https://raw.githubusercontent.com/Pi-Star-Lab/RESCO/{cfg['revision']}"
    for name, net in cfg["networks"].items():
        for filename, expected in net["sha256"].items():
            path = root/name/filename
            if fetch and not path.exists():
                url = f"{base}/resco_benchmark/environments/{name}/{filename}"
                with urlopen(url, timeout=45) as response:
                    payload = response.read()
                if hashlib.sha256(payload).hexdigest() != expected:
                    raise ValueError(f"unexpected upstream bytes for {path}")
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(payload)
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                raise ValueError(f"unexpected input for {path}")


def movement_lanes(links, state):
    """Deduplicate shared lanes. A partially served lane counts as served."""
    incoming, served, outgoing = set(), set(), set()
    for movements, color in zip(links, state, strict=True):
        for src, dst, _ in movements:
            incoming.add(src)
            outgoing.add(dst)
            if color in "Gg":
                served.add(src)
    return sorted(served), sorted(incoming - served), sorted(outgoing)


def simulate(sim, folder, cfg, seed, policy, burst):
    name = folder.name
    net = cfg["networks"][name]
    if policy not in ("sensitive", "local", "fixed"):
        raise ValueError(policy)
    sim.start(["sumo", "-c", str(folder/f"{name}.sumocfg"), "--seed", str(seed),
               "--no-step-log", "--time-to-teleport", "-1", "--step-length", "1"])
    try:
        return _observe(sim, net, cfg, policy, burst)
    finally:
        sim.close()


def _observe(sim, net, cfg, policy, burst):
    tls, clock = sim.trafficlight, sim.simulation
    ids = sorted(tls.getIDList())
    light = net["light"]
    if light != ids[0] or net["begin"] != clock.getTime():
        raise RuntimeError("benchmark light or clock changed")
    links = tls.getControlledLinks(light)
    mapping = {}
    transport = Calendar(burst)
    trace, physical = [], hashlib.sha256()
    exposure = departed = arrived = 0
    expected = None
    for t in range(-cfg["warmup"], cfg["horizon"]):
        if t >= 0:
            now = clock.getTime()
            state = tls.getRedYellowGreenState(light)
            phases = tuple(tls.getPhase(i) for i in ids)
            if expected is not None and (phases[0] != expected[0]) != expected[1]:
                raise RuntimeError(f"unexpected phase progression at {now}")
            if state not in mapping:
                mapping[state] = movement_lanes(links, state)
            served, opposed, outgoing = mapping[state]
            a = tuple(map(sim.lane.getLastStepHaltingNumber, served))
            b = tuple(map(sim.lane.getLastStepHaltingNumber, opposed))
            counts = tuple(map(sim.lane.getLastStepVehicleNumber, outgoing))
            exposure += sum(a) + sum(b)
            sample = sum(counts) if policy == "sensitive" else 0
            _, received = transport.step(t, sample)
            remaining = tls.getNextSwitch(light) - now
            eligible = (policy != "fixed" and remaining > 1 and sum(b) > 0
                        and "y" not in state.lower() and bool(served)
                        and tls.getSpentDuration(light) >= cfg["minimum_green"])
            frame = Frame(2*sum(a), 2*sum(b), True, eligible, sample, False)
            if eligible and request(frame, received):
                tls.setPhaseDuration(light, 1)
            after = tls.getNextSwitch(light) - now
            changed = after != remaining
            if changed != (eligible and request(frame, received)) or (changed and after != 1):
                raise RuntimeError(f"timer write mismatch at {now}")
            expected = phases[0], after == 0
            trace.append(Frame(frame.main_queue, frame.side_queue, True, eligible, sample, changed))
            physical.update(repr((t, phases, state, remaining, after, a, b, counts)).encode())
        sim.simulationStep()
        if clock.getCollidingVehiclesNumber() or clock.getStartingTeleportNumber():
            raise RuntimeError(f"collision or teleport at {clock.getTime()}")
        if t >= 0:
            entered, left = sorted(clock.getDepartedIDList()), sorted(clock.getArrivedIDList())
            departed += len(entered)
            arrived += len(left)
            physical.update(repr((entered, left, sim.vehicle.getIDCount())).encode())
    if (tls.getPhase(light) != expected[0]) != expected[1]:
        raise RuntimeError("unexpected final phase progression")
    return trace, dict(actions="".join("1" if f.switched else "0" for f in trace),
                       observed_sha256=physical.hexdigest(), queue_seconds=exposure,
                       departed=departed, arrived=arrived, active=sim.vehicle.getIDCount(),
                       pending=len(clock.getPendingVehicles()))
