"""Restore archived studies in a new directory and compare their regenerated reports."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT/"docs/redesign"
ARCHIVES = DOCS/"review_v1/archives.json"


def restore(name, target):
    expected = json.loads(ARCHIVES.read_bytes())[name]
    archive = DOCS/f"{name}_v1/evidence.zip"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        raise ValueError(f"archive checksum mismatch for {name}")
    with zipfile.ZipFile(archive) as bundle:
        for item in bundle.namelist():
            path = (target/item).resolve()
            if not path.is_relative_to(target.resolve()) or path.exists():
                raise ValueError(f"invalid or repeated entry {item}")
        bundle.extractall(target)
        return len(bundle.namelist())


def compare(a, b):
    """Compare logical contents across OS newline and gzip header differences."""
    def content(path):
        raw = path.read_bytes()
        if path.suffix == ".gz":
            raw = gzip.decompress(raw)
        return raw.replace(b"\r\n", b"\n")

    if content(a) != content(b):
        raise ValueError(f"regeneration mismatch in {a}")


def check(name, args, target):
    report = target/f"{name}_v1" if name != "duration" else target/"duration_check.json"
    script = ROOT/"scripts"/("check_external.py" if name == "public" else f"check_{name}.py")
    cmd = [sys.executable, str(script), *[str(target/a) for a in args], "--export", str(report)]
    with (target/f"{name}.log").open("x", encoding="utf8") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    original = DOCS/report.name
    if report.is_file():
        compare(original, report)
        return 1
    files = {p.name for p in original.iterdir() if p.name != "evidence.zip"}
    extra = {"outcomes.csv"} if name == "warm" else set()
    if files | extra != {p.name for p in report.iterdir()}:
        raise ValueError(f"wrong report inventory for {name}")
    if extra:
        compare(report/"outcomes.csv", report/"outcomes.csv.gz")
    for filename in files:
        compare(original/filename, report/filename)
    return len(files)


def rebuild(target):
    target.mkdir(parents=True, exist_ok=False)
    studies = dict(public=["public_001"], warm=["warm_ref_001", "warm_grouped_001",
                   "warm_scaling_001"], transfer=["transfer_001"], boundary=["boundary_001", "fixed_001"])
    files = reports = 0
    for name, args in studies.items():
        files += restore(name, target)
        reports += check(name, args, target)
        print(f"{name} verified", flush=True)
    reports += check("duration", ["warm_ref_001", "transfer_001"], target)
    print(f"Verified {files} archive entries and {reports} regenerated files", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="fresh output directory")
    rebuild(parser.parse_args().target.resolve())
