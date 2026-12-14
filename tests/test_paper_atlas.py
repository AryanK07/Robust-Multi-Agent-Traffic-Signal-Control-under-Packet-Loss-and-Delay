"""Regression checks for the descriptive manuscript exhibits."""

import json
from pathlib import Path

import pytest


@pytest.fixture
def paper(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/"scripts"))
    import paper_atlas
    return paper_atlas


def test_recovery_includes_first_healthy_tick(paper):
    assert paper.followup("0"*130, 119, 10) == 1
    assert paper.followup("0"*130, 110, 10) == 10
    assert paper.followup("0"*130, 120, 10) == 0
    with pytest.raises(ValueError):
        paper.followup("0"*130, 121, 10)


def test_paper_assets_from_release(paper, tmp_path):
    from PIL import Image

    output = tmp_path/"assets"
    paper.export(paper.DOCS, output)
    data = json.loads((output/"data.json").read_bytes())
    for key, blocks in (("warm", 6), ("transfer", 8)):
        study = data["studies"][key]
        assert len(study["blocks"]) == blocks
        assert study["changed_under_ten"] == 0
        for b in study["blocks"]:
            assert b["horizon"] == 130
            assert b["followup_min"] == 1 and b["followup_max"] == 99
            assert b["under_ten"] == 2*sum(range(1, 10))
    cuts = json.loads((paper.DOCS/"duration_check.json").read_bytes())["warm"]["blocks"]
    assert [r["hi"] for r in data["example"][:-1]] == (
        cuts["cut-ingolstadt7-300-94101"]["nonempty_cuts"]["105-0"])
    assert len(data["fixed_ms"]) == len(data["repeated_ms"]) == 4
    for name in ("decisions", "timings"):
        with Image.open(output/"figures"/f"{name}.png") as fig:
            assert all(abs(v-300) < .01 for v in fig.info["dpi"])


def test_no_silent_mispairing_of_timing_caps(paper):
    with pytest.raises(ValueError, match="caps"):
        paper.render(dict(studies={}, example=[], fixed_ms=[[10]], repeated_ms=[[60]]))
