"""Small deterministic extension fixture. All sensor values come from SUMO."""

import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from .corridor import network
from .partition import Frame, accepts


def routes(profile, cfg):
    """One persistent outgoing vehicle plus staggered entries or early exits."""
    settings = cfg["traffic"]
    root = ET.Element("routes")
    ET.SubElement(root, "vType", id="slow", sigma="0", speedDev="0", maxSpeed="1")
    ET.SubElement(root, "vType", id="car", sigma="0", speedDev="0")
    for name, edges in (("down", "XY"), ("main", "AX XB"), ("side", "WX XY YE")):
        ET.SubElement(root, "route", id=name, edges=edges)

    def vehicle(name, path, depart, pos, **kwargs):
        slow = path == "down"
        ET.SubElement(root, "vehicle", id=name, route=path, type="slow" if slow else "car",
                      depart=str(depart), departPos=str(pos), departSpeed="1" if slow else "0",
                      **kwargs)

    vehicle("persistent", "down", 0, settings["persistent_position"])
    for i, pos in enumerate(settings["background_positions"][:profile["early"]]):
        vehicle(f"early{i}", "down", 0, pos,
                arrivalPos=str(pos + settings["background_distance"]))
    for i, pos in enumerate(settings["background_positions"][:profile["late"]]):
        vehicle(f"late{i}", "down", settings["late_depart"], pos)
    if profile["served"]:
        vehicle("served", "main", settings["served_depart"], settings["approach_position"])
    vehicle("opposed", "side", settings["opposed_depart"], settings["approach_position"])
    return ET.tostring(root, encoding="utf-8")


def make_inputs(folder: Path, cfg):
    folder.mkdir()
    network(folder)
    # Remove netconvert's dated XML comment and pin only the fixture's first green.
    net = folder/"road.net.xml"
    road = ET.parse(net)
    target = cfg["light"]
    phase = road.find(f".//tlLogic[@id='{target}']/phase")
    if phase is None or phase.get("state") != "Gr":
        raise ValueError("unexpected phase plan")
    if not any(x.get("from") == "AX" and x.get("linkIndex") == "0"
               for x in road.findall(f".//connection[@tl='{target}']")):
        raise ValueError("unexpected served movement")
    phase.set("duration", str(cfg["first_green"]))
    road.write(net, encoding="utf-8")
    for name, profile in cfg["profiles"].items():
        (folder/f"{name}.rou.xml").write_bytes(routes(profile, cfg))
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.glob("*.xml"))}


def workload(name, spec, inputs):
    """Use archived healthy observations or two deterministic extremes."""
    n = spec["horizon"]
    if name in ("insensitive", "alternating"):
        q = 2 if name == "insensitive" else 1
        frames = [Frame(q, 0, True, True, 2*(t % 2), q == 1 and t % 2 == 1)
                  for t in range(n)]
    else:
        raw = json.loads((inputs/f"{name}.json").read_bytes())
        frames = [Frame(*f) for f in raw]
    if len(frames) != n or any(accepts(f, f.sample) != f.switched for f in frames):
        raise ValueError("invalid healthy workload")
    return frames


def trace_digest(frames):
    from dataclasses import astuple

    raw = json.dumps([astuple(f) for f in frames], separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()
