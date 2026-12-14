# Outage Atlas development census

Calls include one healthy reference per arm. Timing includes raw output and excludes validation.
Wait changes are seconds per departed vehicle against the same healthy pressure controller.
Request only counts windows changing upstream requests without changing accepted switches.

| Profile and seed | Direct | Nominal only | Per onset/mode | Grouped | Request only | Switch changed | Wait range | Unfinished cases |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| balanced-62011 | 193 | 6 | 3 | 3 | 49 | 5 | -0.217 to 0.000 | 0 |
| balanced-62012 | 193 | 16 | 6 | 4 | 65 | 15 | -0.264 to 0.000 | 0 |
| balanced-62013 | 193 | 24 | 5 | 3 | 37 | 23 | -0.255 to 0.075 | 0 |
| arterial-62011 | 193 | 19 | 5 | 5 | 47 | 18 | 0.000 to 0.907 | 192 |
| arterial-62012 | 193 | 66 | 13 | 9 | 24 | 65 | -0.216 to 0.142 | 192 |
| arterial-62013 | 193 | 2 | 2 | 2 | 25 | 1 | 0.000 to 0.031 | 192 |

All interval, execution and recorded traffic comparisons passed.

~~~json
{
  "direct_runs": 1158,
  "grouped_runs": 26,
  "nominal_only_runs": 133,
  "onset_only_runs": 34,
  "changed_switches": 127,
  "request_only": 247,
  "censored": 576,
  "comparisons": 5018,
  "direct_seconds": 46.66726550000021,
  "grouped_seconds": 1.0686448000196833,
  "wait_counts": {
    "same": 1025,
    "lower": 28,
    "higher": 99
  }
}
~~~
