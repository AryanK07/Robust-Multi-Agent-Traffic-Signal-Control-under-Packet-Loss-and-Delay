# Outage Atlas review candidate 1

**Scope.** Rebuild the public pilot, operating study, two-controller transfer study, duration checks and boundary study. All commands run from the repository root on the research branch. Earlier development runs have [separate instructions](REPRODUCTION.md). This is a review snapshot. It confers no new software license.

[Investigator packet](REVIEW_PACKET.md) · [Method and assumptions](FORMAL_ANALYSIS.md) · [Source inventory](review_v1/archives.json) · [Benchmark configuration](../../configs/atlas_external.yaml)

## Environment

Use a fresh checkout and a clean Windows x64 CPython 3.14.0 environment. Install the external SUMO 1.27.1 binaries including netconvert on PATH for simulator tests. The archive-only path uses the recorded observations and needs no city downloads, native SUMO executable or GPU. The [Windows version lock](../../requirements-atlas-lock.txt) includes the shared numerical and SUMO pins plus test dependencies. It pins package versions, not wheel hashes. Use the local source directly to avoid loading another checkout through an editable installation.

```powershell
python -m venv .venv
$env:PATH = (Resolve-Path .venv/Scripts).Path + ";" + $env:PATH
$env:PYTHONPATH = (Resolve-Path src).Path
$env:PYTHONUTF8 = "1"
python -m pip install --only-binary=:all: -r requirements-atlas-lock.txt
python -m pip check
python -m compileall -q src scripts tests
python -m pytest -q tests/test_review_atlas.py tests/test_duration.py tests/test_boundary_audit.py
```

## Offline audit

```powershell
python scripts/review_atlas.py results/outage_atlas/review_rc1
python scripts/plot_atlas_review.py results/outage_atlas/review_rc1 results/outage_atlas/review_rc1/figures
```

Use a new review directory each time. The [verifier](../../scripts/review_atlas.py) first checks SHA-256 before extracting each bundle. It runs the separate checkers, saves logs, and compares each reconstructed file with the tracked report. It ignores gzip headers and CRLF differences. The extra uncompressed operating table must equal its gzip copy. Expect 413 entries and 25 matching published files. Failures leave the partial export available. Fingerprints establish recorded equality within the observed variables. They cannot verify unobserved state or replace independent review.

|Archive with original logs|Collection commit(s)|What the audit checks|
|---|---|---|
|[Pilot](public_v1/evidence.zip)|4bef4dd|Public-network cases, timing and utility decisions|
|[Operating](warm_v1/evidence.zip)|0288787 and 84db114|Census, full records, timing and scaling|
|[Transfer](transfer_v1/evidence.zip)|0697814|Actions, timer writes, class recovery and sensitivity|
|[Boundaries](boundary_v1/evidence.zip)|873dd68|Designed SUMO cases and fixed-start cost|
|[Duration output](duration_check.json)|Retrospective use of operating and transfer data|First differences and identical pairs|

The compressed records are tracked because the original timings and trajectories cannot be recovered exactly from a repeat simulation. The three city bundles contain measured outputs and logs. Upstream city networks and demand remain outside Git. The boundary bundle includes the small generated crossing. See each manifest for full source hashes or revision, configuration, seeds and versions.

## Fresh simulations

```powershell
netconvert --version
python -m pytest -q
python scripts/run_external.py --fetch
python scripts/run_boundary.py physical --output results/outage_atlas/rc1_physical
python scripts/run_boundary.py fixed --output results/outage_atlas/rc1_fixed
python scripts/check_boundary.py results/outage_atlas/rc1_physical results/outage_atlas/rc1_fixed --export results/outage_atlas/rc1_checked
```

The fetch command retrieves and verifies eight files at the [pinned RESCO revision](https://github.com/Pi-Star-Lab/RESCO/tree/f1ed9a174f8de41fc9d8689373b836bc882570dc/resco_benchmark/environments) by Ault and Sharon. Retain the upstream notices for [Cologne3](https://github.com/Pi-Star-Lab/RESCO/blob/f1ed9a174f8de41fc9d8689373b836bc882570dc/resco_benchmark/environments/cologne3/LICENSE) (CC BY-NC-SA 3.0) and [Ingolstadt7](https://github.com/Pi-Star-Lab/RESCO/blob/f1ed9a174f8de41fc9d8689373b836bc882570dc/resco_benchmark/environments/ingolstadt7/LICENSE) (GPL v3). Verify hashes again with `python scripts/run_external.py`. The boundary commands can run independently of RESCO downloads. The earlier city campaigns use the SUMO network subsets outside leaderboard conditions. No repository-wide LICENSE file was found. Confirm project authorship, permissions and reuse terms before a public software release.

Optional, much longer city reconstructions follow. Use fresh output names in a clean checkout and keep stderr logs outside the inventoried directories. Compare action sequences, traffic records and Boolean timing decisions separately. New wall times, timestamps and source manifests are expected to differ. The earlier designs are frozen in the [pilot](EXTERNAL_PROTOCOL.md), [operating](WARM_PROTOCOL.md) and [transfer](TRANSFER_PROTOCOL.md) protocols.

```powershell
$base = "results/outage_atlas"
python scripts/run_external.py --output "$base/rc1_pilot" 2> "$base/rc1_pilot.log"
python scripts/check_external.py "$base/rc1_pilot" --export "$base/rc1_pilot_checked"
python scripts/run_warm.py --output "$base/rc1_ref" 2> "$base/rc1_ref.log"
python scripts/run_warm_grouped.py --output "$base/rc1_groups" 2> "$base/rc1_groups.log"
python scripts/run_warm_scaling.py --output "$base/rc1_long" 2> "$base/rc1_long.log"
python scripts/check_warm.py "$base/rc1_ref" "$base/rc1_groups" "$base/rc1_long" --export "$base/rc1_operating"
python scripts/run_transfer.py --output "$base/rc1_transfer" 2> "$base/rc1_transfer.log"
python scripts/check_transfer.py "$base/rc1_transfer" --export "$base/rc1_transfer_checked"
python scripts/check_duration.py "$base/rc1_ref" "$base/rc1_transfer" --export "$base/rc1_duration.json"
```

## Figures and adverse findings

![Decision boundaries and controller activity](review_v1/figures/decisions.png)

[Boundary records](boundary_v1/cases.csv) · [Operating effects](warm_v1/effects.csv) · [Transfer effects](transfer_v1/modes.csv) · [Operating first decisions](warm_v1/decisions.csv) · [Transfer first decisions](transfer_v1/decisions.csv)

In the left panel each row fixes the start. The first withheld extension marks the split between lengths. The right panel includes inactive controller and city combinations. The 250 operating windows reduce to three first-decision points and the 166 transfer windows to two. The public pilot missed both utility and runtime criteria. The transfer study missed its sensitivity criterion. The designed fixture supplies positive mechanism coverage only.

![Compact and end-to-end timings on separate workloads](review_v1/figures/timings.png)

[Fixed-onset stage measurements](boundary_v1/scaling.csv) · [Operating runtime measurements](warm_v1/times.csv) · [Plot source](../../scripts/plot_atlas_review.py)

Compact matching passed the long-cap criterion. Prefix replay took less time at the shortest city cap. The tree used more Python memory and missed the complete operating runtime criterion. Neither panel estimates travel time. Original runs included a warning about optional PyArrow 25.0.1 and libarrow2300. The clean dependency set omits PyArrow. All archived logs remain available.
