# Transfer across two signal decisions

[Design](../TRANSFER_PROTOCOL.md) · [Verification](verification.json) · [By mode](modes.csv) · [Full case records](cases.csv.gz)

All 14,400 interruptions and 8 healthy references passed the exhaustive audit. Each grouping method used 12 physical runs. 166 windows changed an action at 2 distinct controller, block and first-tick combinations.

The sensitivity criterion across both controllers and cities failed.

## Healthy activity and interruption response

Healthy writes count timer adjustments over the full controlled trace. After priming counts those from tick 30 forward. Exposed windows had an altered count on an eligible tick up to and including first divergence. Each row includes 1,800 interruption windows.

|Rule|City, offset and seed|Healthy writes|After priming|Exposed|Changed|First ticks|Classes|
|---|---|---:|---:|---:|---:|---:|---:|
|cut|cologne3-600-96101|6|5|335|0|0|1|
|cut|cologne3-1200-96102|9|6|623|166|2|5|
|cut|ingolstadt7-600-96101|5|4|385|0|0|1|
|cut|ingolstadt7-1200-96102|4|3|163|0|0|1|
|extend|cologne3-600-96101|0|0|144|0|0|1|
|extend|cologne3-1200-96102|0|0|294|0|0|1|
|extend|ingolstadt7-600-96101|0|0|149|0|0|1|
|extend|ingolstadt7-1200-96102|0|0|94|0|0|1|

## Stopped-vehicle exposure

Counts and ranges compare each interruption with its own healthy reference. Queue exposure is censored at the observation horizon.

|Rule|City, offset and seed|Mode|Eligible altered ticks across windows|Changed|Lower|Higher|Δ veh·s|
|---|---|---|---:|---:|---:|---:|---:|
|cut|cologne3-600-96101|loss|157|0|0|0|0 to 0|
|cut|cologne3-600-96101|delay-4|178|0|0|0|0 to 0|
|cut|cologne3-1200-96102|loss|628|83|0|83|0 to 47|
|cut|cologne3-1200-96102|delay-4|618|83|0|83|0 to 47|
|cut|ingolstadt7-600-96101|loss|185|0|0|0|0 to 0|
|cut|ingolstadt7-600-96101|delay-4|200|0|0|0|0 to 0|
|cut|ingolstadt7-1200-96102|loss|80|0|0|0|0 to 0|
|cut|ingolstadt7-1200-96102|delay-4|83|0|0|0|0 to 0|
|extend|cologne3-600-96101|loss|72|0|0|0|0 to 0|
|extend|cologne3-600-96101|delay-4|72|0|0|0|0 to 0|
|extend|cologne3-1200-96102|loss|148|0|0|0|0 to 0|
|extend|cologne3-1200-96102|delay-4|148|0|0|0|0 to 0|
|extend|ingolstadt7-600-96101|loss|85|0|0|0|0 to 0|
|extend|ingolstadt7-600-96101|delay-4|64|0|0|0|0 to 0|
|extend|ingolstadt7-1200-96102|loss|47|0|0|0|0 to 0|
|extend|ingolstadt7-1200-96102|delay-4|47|0|0|0|0 to 0|

## First different action

Overlapping windows can share one decision. Healthy write 1 indicates the healthy controller adjusted the timer and the interruption prevented it.

|Rule|Block|Tick|Healthy write|Fresh count|Received counts|Loss|Delay|
|---|---|---:|---:|---:|---|---:|---:|
|cut|cologne3-1200-96102|53|1|5|0 1 2 3 4|55|55|
|cut|cologne3-1200-96102|82|1|2|0|28|28|

Zero action changes imply one observed class. These cells only test invariance. Repeated windows are dependent. One run per grouping method does not establish timing superiority.
