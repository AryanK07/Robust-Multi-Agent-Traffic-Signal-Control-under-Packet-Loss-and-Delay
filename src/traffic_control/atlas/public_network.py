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


def extension_target(remaining, elapsed, nominal, green, cfg):
    """An extension moves the end beyond nominal duration, disabling a second grant."""
    if (green and remaining == 1 and elapsed >= cfg["minimum_green"]
            and elapsed + remaining == nominal):
        return 1 + cfg["extension_seconds"]
    return None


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
    controller = cfg.get("controller", "cut")
    if controller not in ("cut", "extend") or (controller == "extend" and policy != "sensitive"):
        raise ValueError("invalid controller")
    extension = controller == "extend"
    writes = []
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
            green = "y" not in state.lower() and bool(served)
            if extension:
                target = extension_target(remaining, tls.getSpentDuration(light),
                                          tls.getPhaseDuration(light), green, cfg)
                eligible = target is not None
            else:
                target = 1
                eligible = (policy != "fixed" and remaining > 1 and sum(b) > 0
                            and green and tls.getSpentDuration(light) >= cfg["minimum_green"])
            # main_green selects the strict inequality direction in the inverse rule.
            frame = Frame(2*sum(a), 2*sum(b), not extension, eligible, sample, False)
            requested = eligible and request(frame, received)
            if requested:
                tls.setPhaseDuration(light, target)
            after = tls.getNextSwitch(light) - now
            changed = after != remaining
            if changed != requested or (changed and after != target):
                raise RuntimeError(f"timer write mismatch at {now}")
            if "controller" in cfg and changed:
                writes.append([t, phases[0], tls.getSpentDuration(light),
                               tls.getPhaseDuration(light), remaining, after])
            expected = phases[0], after == 0
            trace.append(Frame(frame.main_queue, frame.side_queue, frame.main_green, eligible, sample, changed))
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
    extra = {"writes": writes} if "controller" in cfg else {}
    return trace, dict(actions="".join("1" if f.switched else "0" for f in trace), **extra,
                       observed_sha256=physical.hexdigest(), queue_seconds=exposure,
                       departed=departed, arrived=arrived, active=sim.vehicle.getIDCount(),
                       pending=len(clock.getPendingVehicles()))
