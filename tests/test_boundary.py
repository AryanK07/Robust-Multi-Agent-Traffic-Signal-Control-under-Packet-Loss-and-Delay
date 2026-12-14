import shutil
from pathlib import Path

import pytest
import yaml

from traffic_control.atlas.boundary import make_inputs, trace_digest, workload
from traffic_control.atlas.fixed import expand, expected, schedule
from traffic_control.atlas.partition import Frame
from traffic_control.atlas.ranges import METHODS, prepare_bands

CONFIGS = Path(__file__).resolve().parents[1]/"configs"
CFG = yaml.safe_load((CONFIGS/"atlas_boundary.yaml").read_bytes())


@pytest.mark.sumo
def test_fixture_inputs_match_pins(tmp_path):
    if not shutil.which("netconvert"):
        pytest.skip("requires SUMO netconvert")
    assert make_inputs(tmp_path/"new", CFG) == CFG["xml_sha256"]
    with pytest.raises(FileExistsError):
        make_inputs(tmp_path/"new", CFG)


def test_scaling_input_pins_and_schedule():
    spec = CFG["scaling"]
    for name in spec["traces"]:
        assert trace_digest(workload(name, spec, CONFIGS/"atlas_traces")) == CFG["trace_sha256"][name]
    rows = list(schedule(spec))
    assert rows == list(schedule(spec))
    assert len({tuple(row.values()) for row in rows}) == len(rows) == 576


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("name,upper", [("alternating", 0), ("insensitive", 6)])
def test_split_query_repeatable_and_matches_direct_decisions(method, name, upper):
    trace = workload(name, {"horizon": 9}, None)
    args = trace, [1, 2, 3], [0, 4], 6
    query = prepare_bands(*args, method)
    compact, mask = expected(*args)
    assert query() == compact == query()
    assert set(compact.values()) == {(0, upper)}
    assert expand(compact, *args[1:]) == mask == bytes([int(bool(upper))])*36


def test_expand_handles_zero_absent_and_nonzero_lower_bound():
    bands = {(1, 0): (0, 0), (1, 4): None, (2, 0): (2, 3), (2, 4): (0, 1)}
    assert list(expand(bands, [1, 2], [0, 4], 3)) == [0]*7 + [1, 1, 1, 0, 0]


def test_direct_extension_tie_and_priming():
    trace = [Frame(2, 0, False, True, z, z < 2) for z in [1, 1, 2, 3]]
    assert expected(trace, [1], [0], 3) == ({(1, 0): (0, 1)}, bytes([1, 0, 0]))
    with pytest.raises(ValueError):
        expected(trace, [0], [0], 3)
