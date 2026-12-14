# Public network pilot

[Frozen design](../EXTERNAL_PROTOCOL.md) · [Cases](cases.csv) · [Timings and provenance](pilot.json) · [Cost table](cost.csv)

All 1,200 interruptions and 10 healthy references passed the exhaustive checks. The two negative controls used one seed per network. The main comparison covers 720 interruptions.

- The utility criterion failed. The runtime criterion failed.
- Atlas took 1.010 times the pooled wall time of the fastest alternative (replay). The predeclared cutoff was 0.900 plus lower time in each city.
- Both cross-onset methods target exactly the same action classes. Their simulation counts should agree.

## Cost by network, excluding controls

Times are sums of within-block medians in seconds. Each count includes one healthy simulation per block. Repeats for Atlas and replay measure host variation.

|Network|Method|Runs|Wall (s)|CPU (s)|
|---|---|---:|---:|---:|
|cologne3|exhaustive|363|29.7372|29.2188|
|cologne3|nominal|63|4.8128|4.7344|
|cologne3|onset|32|2.5635|2.5469|
|cologne3|replay|21|1.6054|1.5625|
|cologne3|atlas|21|1.6316|1.5938|
|ingolstadt7|exhaustive|363|41.2628|40.6094|
|ingolstadt7|nominal|3|0.3329|0.3281|
|ingolstadt7|onset|3|0.3469|0.3438|
|ingolstadt7|replay|3|0.3355|0.3281|
|ingolstadt7|atlas|3|0.3283|0.3281|
|pooled|exhaustive|726|71.0000|69.8281|
|pooled|nominal|66|5.1457|5.0625|
|pooled|onset|35|2.9105|2.8906|
|pooled|replay|24|1.9409|1.8906|
|pooled|atlas|24|1.9600|1.9219|

## Action and queue effects

Each row compares interruption windows with that block's healthy reference. Queue exposure sums stopped incoming vehicles over observed seconds. Lower and higher count strict changes. The range includes unchanged windows.

|Block|Classes|Action changed|Healthy veh·s|Lower|Higher|Δ range (veh·s)|
|---|---:|---:|---:|---:|---:|---:|
|cologne3-83101-sensitive|9|20|335|5|15|-71 to 152|
|cologne3-83102-sensitive|6|20|324|16|4|-70 to 52|
|cologne3-83103-sensitive|6|20|370|10|10|-50 to 18|
|cologne3-83101-local|1|0|246|0|0|0 to 0|
|cologne3-83101-fixed|1|0|543|0|0|0 to 0|
|ingolstadt7-83101-sensitive|1|0|60|0|0|0 to 0|
|ingolstadt7-83102-sensitive|1|0|49|0|0|0 to 0|
|ingolstadt7-83103-sensitive|1|0|59|0|0|0 to 0|
|ingolstadt7-83101-local|1|0|60|0|0|0 to 0|
|ingolstadt7-83101-fixed|1|0|73|0|0|0 to 0|

## Matching alone

Healthy traces only. Median milliseconds per block for expanded membership on the denser diagnostic grid. This excludes SUMO and does not validate physical outcomes for the additional cases.

|Block|Cases|Replay (ms)|Atlas (ms)|Replay / Atlas|
|---|---:|---:|---:|---:|
|cologne3-83101-sensitive|9720|40.102|3.436|11.67|
|cologne3-83102-sensitive|9720|41.174|3.475|11.85|
|cologne3-83103-sensitive|9720|40.455|3.226|12.54|
|ingolstadt7-83101-sensitive|9720|38.785|3.187|12.17|
|ingolstadt7-83102-sensitive|9720|40.694|3.412|11.93|
|ingolstadt7-83103-sensitive|9720|39.933|3.136|12.74|

## Interpretation limits

One receiver per network, one aggregate message, shared demand files, short horizons and one machine. The observation window ends before all vehicles clear. Ingolstadt has a background green conflict warning. No inference on field safety, traffic benefit or independent-day variability. In cases.csv read case, owner and actions as text. Cases use start-length-extra, where extra zero denotes loss except for the all-zero healthy reference.

See the [exploratory diagnostic](diagnostic.csv) and [interpretation](../PUBLIC_FINDINGS.md) for the effect of start time.
