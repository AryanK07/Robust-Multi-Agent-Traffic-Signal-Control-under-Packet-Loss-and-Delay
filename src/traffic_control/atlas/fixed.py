"""Fixed-grid measurements on healthy inputs, independent of simulation."""

import gc
import hashlib
import random
from time import perf_counter_ns
import tracemalloc

from .ranges import METHODS, prepare_bands


def expand(intervals, starts, extras, limit):
    """Dense binary membership in onset, mode, positive duration order."""
    result = bytearray(len(starts)*len(extras)*limit)
    offset = 0
    for s in starts:
        for d in extras:
            band = intervals[s, d]
            if band and band[1]:
                lo, hi = max(1, band[0]), band[1]
                result[offset+lo-1:offset+hi] = b"\x01"*(hi-lo+1)
            offset += limit
    return result


def expected(trace, starts, extras, limit):
    """Direct decision comparison on a healthy reference with a populated cache."""
    bands, mask = {}, bytearray()
    for s in starts:
        if not 0 < s <= len(trace)-limit:
            raise ValueError("requires a primed trace and complete windows")
        for d in extras:
            length = limit
            for t in range(s, s+limit):
                f = trace[t]
                source = max(s-1, t-d) if d else s-1
                z = trace[source].sample
                q = f.main_queue-f.side_queue
                if (f.eligible and (z > q if f.main_green else z < q)) != f.switched:
                    length = t-s
                    break
            bands[s, d] = (0, length)
            mask.extend(bytes([1])*length + bytes(limit-length))
    return bands, mask


def schedule(spec):
    rng = random.Random(spec["seed"])
    for name in spec["traces"]:
        for cap in spec["limits"]:
            for kind, count in (("ns", spec["repeats"]), ("bytes", spec["memory_repeats"])):
                for i in range(count):
                    for method in rng.sample(METHODS, len(METHODS)):
                        yield dict(trace=name, cap=cap, unit=kind, round=i, method=method)


def peak():
    value = tracemalloc.get_traced_memory()[1]
    tracemalloc.reset_peak()
    return value


def measure(trace, starts, extras, row, target):
    args = trace, starts, extras, row["cap"], row["method"]
    gc.collect()
    if row["unit"] == "bytes":
        tracemalloc.start()
        try:
            query = prepare_bands(*args)
            build = peak()
            compact = query()
            match = peak()
            dense = expand(compact, starts, extras, row["cap"])
            report = peak()
        finally:
            tracemalloc.stop()
        total, full = max(build, match), max(build, match, report)
    else:
        t0 = perf_counter_ns()
        query = prepare_bands(*args)
        t1 = perf_counter_ns()
        compact = query()
        t2 = perf_counter_ns()
        dense = expand(compact, starts, extras, row["cap"])
        t3 = perf_counter_ns()
        build, match, report = t1-t0, t2-t1, t3-t2
        total, full = t2-t0, t3-t0
    if (compact, dense) != target:
        raise ValueError(f"output mismatch on {row}")
    return dict(row, build=build, match=match, expand=report, compact=total, full=full,
                digest=hashlib.sha256(dense).hexdigest())
