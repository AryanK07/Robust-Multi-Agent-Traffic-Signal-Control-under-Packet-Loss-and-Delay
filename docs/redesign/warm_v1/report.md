# Warm receiver results

[Design](../WARM_PROTOCOL.md) · [Verification](verification.json) · [Traffic effects](effects.csv) · [Paired timings](times.csv) · [Scaling](scaling.csv)

All 10,800 windows passed the action and outcome checks. Each grouped method required 13 representative runs for 10,806 cases including healthy references. An interruption changed at least one timer adjustment in 250 windows.

- Sensitivity in both cities passed.
- End-to-end runtime criterion failed.
- Compact matching criterion at 900 seconds passed.

## Operating interruptions

Rows compare each burst with the healthy run in that block. Lower and higher count strict changes in stopped-vehicle exposure. First ticks count distinct times of first action divergence. Many overlapping bursts can share a single decision.

|City, offset and seed|Mode|Windows|Changed|First ticks|Lower|Higher|Δ veh·s range|
|---|---|---:|---:|---:|---:|---:|---:|
|cologne3-300-94101|loss|900|45|1|36|9|-14 to 3|
|cologne3-300-94101|delay-4|900|45|1|36|9|-14 to 3|
|cologne3-900-94102|loss|900|55|1|55|0|-13 to 0|
|cologne3-900-94102|delay-4|900|55|1|55|0|-13 to 0|
|cologne3-1500-94103|loss|900|0|0|0|0|0 to 0|
|cologne3-1500-94103|delay-4|900|0|0|0|0|0 to 0|
|ingolstadt7-300-94101|loss|900|22|1|22|0|-14 to 0|
|ingolstadt7-300-94101|delay-4|900|28|1|28|0|-14 to 0|
|ingolstadt7-900-94102|loss|900|0|0|0|0|0 to 0|
|ingolstadt7-900-94102|delay-4|900|0|0|0|0|0 to 0|
|ingolstadt7-1500-94103|loss|900|0|0|0|0|0 to 0|
|ingolstadt7-1500-94103|delay-4|900|0|0|0|0|0 to 0|

## Exploratory first-decision breakdown

Count each block and first tick once across modes. On eligible ticks the receiver shortens green when the received count exceeds twice the difference between served and opposed queues. The last column lists all received counts observed at the first divergence. Ticks are relative to controller activation.

|Block|Tick|Loss|Delay|Threshold|Fresh|Received under interruption|
|---|---:|---:|---:|---:|---:|---|
|cologne3-300-94101|110|45|45|2|3|0 1 2|
|cologne3-900-94102|91|55|55|4|5|1 4|
|ingolstadt7-300-94101|108|22|28|0|1|0|

## End-to-end grouped cost

Median seconds and full range over three sequential repetitions. Includes initialization, controlled simulation, mapping and JSON encoding. Disk writes are excluded.

|Block|Runs per arm|Prefix|Pilot Atlas|Tree|
|---|---:|---:|---:|---:|
|cologne3-1500-94103|1|0.081 (0.080–0.083)|0.082 (0.081–0.082)|0.081 (0.080–0.082)|
|cologne3-300-94101|4|0.322 (0.321–1.137)|0.319 (0.315–0.330)|0.321 (0.320–0.325)|
|cologne3-900-94102|2|0.259 (0.258–0.282)|0.262 (0.262–0.270)|0.257 (0.254–0.259)|
|ingolstadt7-1500-94103|1|0.159 (0.141–0.170)|0.158 (0.145–0.171)|0.152 (0.146–0.158)|
|ingolstadt7-300-94101|4|0.496 (0.496–0.652)|0.574 (0.503–0.577)|0.535 (0.503–0.624)|
|ingolstadt7-900-94102|1|0.161 (0.157–0.161)|0.173 (0.155–0.174)|0.162 (0.154–0.163)|

|Sum of block medians (s)|Prefix|Pilot Atlas|Tree|
|---|---:|---:|---:|
|cologne3|0.66255|0.66232|0.65890|
|ingolstadt7|0.81570|0.90514|0.85019|
|Pooled|1.47825|1.56747|1.50908|

The four-worker exhaustive reference took 399.96 s including storage. The execution and reporting costs differ, so no serial speedup is inferred.

## Compact matching on long healthy traces

Median seconds across nine repeats per city, including preprocessing. No SUMO time or expanded map. Long impaired trajectories were not simulated.

|Length cap (s)|City|Prefix|Pilot Atlas|Tree|
|---:|---|---:|---:|---:|
|10|cologne3|0.00628|0.01228|0.00683|
|10|ingolstadt7|0.00585|0.01050|0.00598|
|60|cologne3|0.01858|0.04134|0.00713|
|60|ingolstadt7|0.01706|0.03363|0.00606|
|300|cologne3|0.05021|0.10166|0.00556|
|300|ingolstadt7|0.05269|0.10761|0.00517|
|900|cologne3|0.05671|0.12043|0.00362|
|900|ingolstadt7|0.07722|0.16046|0.00324|

These nested windows are a finite census. Shared demand and timing repeats do not supply independent traffic days. The data cannot establish field safety, expected outage harm or general runtime superiority.
