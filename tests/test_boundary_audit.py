"""Rebuild the published summaries and test failure detection without SUMO."""

import hashlib
from pathlib import Path
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT/"docs/redesign/boundary_v1"


@pytest.fixture
def checker(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT/"scripts"))
    import check_boundary
    return check_boundary


def test_locked_archive_rebuild(checker, tmp_path):
    archive = EVIDENCE/"evidence.zip"
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == (
        "817edd5e35e26656a1eca01aa349e2fac652f89e3fbcca70a3a058682408c931")
    with zipfile.ZipFile(archive) as zipped:
        assert len(zipped.namelist()) == 49
        zipped.extractall(tmp_path)
    physical, fixed = tmp_path/"boundary_001", tmp_path/"fixed_001"
    output = tmp_path/"export"
    checker.audit(physical, fixed, output)
    for name in ["cases.csv", "audit.json", "report.md", "scaling.csv"]:
        assert (output/name).read_text() == (EVIDENCE/name).read_text()
    with (fixed/"measurements.jsonl").open("ab") as stream:
        stream.write(b" ")
    with pytest.raises(ValueError, match="inventory"):
        checker.audit(physical, fixed, None)


def test_time_totals_differ_from_peaks(checker):
    plan = dict(unit="ns", round=0)
    row = dict(plan, build=2, match=4, expand=3, compact=6, full=9, digest="abc")
    checker.validate_trial(row, plan, "abc")
    with pytest.raises(ValueError, match="mask"):
        checker.validate_trial(row, plan, "wrong")
    with pytest.raises(ValueError, match="schedule"):
        checker.validate_trial(row, dict(plan, round=1), "abc")
    row["unit"] = plan["unit"] = "bytes"
    with pytest.raises(ValueError, match="totals"):
        checker.validate_trial(row, plan, "abc")
    checker.validate_trial(dict(row, compact=4, full=4), plan, "abc")


def test_each_city_must_be_faster_even_if_sum_passes(checker):
    rows = [dict(trace=c, cap=900, unit="ns", method=m,
                 compact_median=90 if m == "tree" else 100)
            for c in ("cologne3", "ingolstadt7") for m in checker.METHODS]
    assert checker.criterion(rows)["passed"]
    for row in rows:
        if row["method"] == "tree":
            row["compact_median"] = 100 if row["trace"] == "cologne3" else 50
    assert not checker.criterion(rows)["passed"]
