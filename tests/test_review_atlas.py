"""The release verifier must detect changed evidence and refuse existing outputs."""

import gzip
import hashlib
import json
from pathlib import Path
import zipfile

import pytest


@pytest.fixture
def review(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/"scripts"))
    import review_atlas
    return review_atlas


def test_report_comparison_detects_changed_value(review, tmp_path):
    a, b = tmp_path/"cases.csv", tmp_path/"cases.csv.gz"
    a.write_bytes(b"x,y\r\n1,2\r\n")
    b.write_bytes(gzip.compress(b"x,y\n1,2\n"))
    review.compare(a, b)
    b.write_bytes(gzip.compress(b"x,y\n1,3\n"))
    with pytest.raises(ValueError, match="mismatch"):
        review.compare(a, b)


def test_review_requires_fresh_directory(review, tmp_path):
    with pytest.raises(FileExistsError):
        review.rebuild(tmp_path)


def test_archive_checks_and_no_overwrite(review, tmp_path, monkeypatch):
    inventory = json.loads(review.ARCHIVES.read_bytes())
    assert set(inventory) == {"boundary", "warm", "transfer", "public"}
    for name in inventory:
        assert review.restore(name, tmp_path) > 0
    with pytest.raises(ValueError, match="repeated"):
        review.restore("public", tmp_path)
    path = tmp_path/"wrong.json"
    path.write_text(json.dumps({"public": "0"*64}))
    monkeypatch.setattr(review, "ARCHIVES", path)
    with pytest.raises(ValueError, match="checksum"):
        review.restore("public", tmp_path)


def test_release_figures_render(monkeypatch, tmp_path):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root/"scripts"))
    from plot_atlas_review import generate

    output = tmp_path/"plots"
    generate(root/"docs/redesign", output)
    for figure in ("decisions", "timings"):
        assert (output/f"{figure}.png").read_bytes().startswith(b"\x89PNG")
    with pytest.raises(FileExistsError):
        generate(root/"docs/redesign", output)


def test_clean_clone_repetition(review, tmp_path):
    from check_boundary import audit

    archive = review.DOCS/"review_v1/clean_run.zip"
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == (
        "70d1de177f588041619f2fbf4c2f72516ed086dede59418cd6d96219336f255c")
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(tmp_path)
    output = tmp_path/"checked"
    audit(tmp_path/"rc1_physical", tmp_path/"rc1_fixed", output)
    original = review.DOCS/"boundary_v1"
    review.compare(original/"cases.csv", output/"cases.csv")
    first = json.loads((original/"audit.json").read_bytes())
    repeat = json.loads((output/"audit.json").read_bytes())
    assert first["profiles"] == repeat["profiles"]
    assert first["criterion"]["passed"] == repeat["criterion"]["passed"]
    assert repeat["commit"] == "5ae7aadc7c6a9b98ab19baafe7bb248d752ce00d"
