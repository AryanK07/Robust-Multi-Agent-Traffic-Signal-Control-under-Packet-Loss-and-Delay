"""First incompatible received count under a continuous interruption."""

from math import inf

from .indexed import Index
from .partition import Burst, Frame


def allowed(f: Frame):
    """Inclusive integer counts giving exactly the recorded legal action."""
    if not f.eligible:
        if f.switched:
            raise ValueError("an ineligible frame cannot switch")
        return -inf, inf
    q = f.main_queue - f.side_queue
    if f.main_green:
        return (q+1, inf) if f.switched else (-inf, q)
    return (-inf, q-1) if f.switched else (q, inf)


class ThresholdTree:
    """Each node stores the intersection of acceptable counts in its subtree."""

    def __init__(self, limits):
        self.n = len(limits)
        if not self.n:
            raise ValueError("empty limits")
        self.base = 1 << (self.n-1).bit_length()
        self.nodes = [(-inf, inf)] * (2*self.base)
        self.nodes[self.base:self.base+self.n] = limits
        for i in range(self.base-1, 0, -1):
            a, b = self.nodes[2*i], self.nodes[2*i+1]
            self.nodes[i] = max(a[0], b[0]), min(a[1], b[1])

    def first_failure(self, start, count):
        """Skip compatible subtrees in the suffix, descending the first bad one."""
        if not 0 <= start < self.n:
            raise ValueError("invalid suffix")
        i = self.base+start
        while True:
            while i % 2 == 0:
                i //= 2
            lo, hi = self.nodes[i]
            if not lo <= count <= hi:
                while i < self.base:
                    i *= 2
                    lo, hi = self.nodes[i]
                    if lo <= count <= hi:
                        i += 1
                return i-self.base
            i += 1
            if i & (i-1) == 0:
                return self.n


def _shift_failures(samples, limits, delay):
    """Next violation of the persistent delayed stream for each suffix."""
    n = len(samples)
    failures = [n]*(n+1)
    for t in range(n-1, delay-1, -1):
        a, b = limits[t]
        failures[t] = failures[t+1] if a <= samples[t-delay] <= b else t
    return failures


def _prefix(samples, limits, start, delay, end):
    """One scan for all durations. Split constant and lagged portions."""
    value = samples[start-1] if start else 0
    split = min(start+delay, end) if delay else end
    for t in range(start, split):
        lo, hi = limits[t]
        if not lo <= value <= hi:
            return t
    for t in range(split, end):
        lo, hi = limits[t]
        if not lo <= samples[t-delay] <= hi:
            return t
    return end


METHODS = ("prefix", "atlas", "tree")


def bands(trace, starts, extras, limit, method):
    """Compute every onset/mode band, including length zero if compatible."""
    return prepare_bands(trace, starts, extras, limit, method)()


def prepare_bands(trace, starts, extras, limit, method):
    """Build one index and return a repeatable query over a fixed grid."""
    starts, extras = tuple(starts), tuple(extras)
    if method not in METHODS or not starts or not extras:
        raise ValueError("invalid query")
    for s in starts:
        Burst(s, limit, 0)
        if s + limit > len(trace) or s >= len(trace):
            raise ValueError("window outside trace")
    for d in extras:
        Burst(0, 0, d)
    idx = Index(trace)
    if method == "atlas":
        return lambda: {(s, d): idx.band(s, d, limit) for s in starts for d in extras}
    samples = [f.sample for f in trace]
    limits = [allowed(f) for f in trace]
    tree, shifted = None, {}
    if method == "tree":
        tree = ThresholdTree(limits)
        shifted = {d: _shift_failures(samples, limits, d) for d in extras if 0 < d < limit}
    return lambda: _query(idx, starts, extras, limit, method, samples, limits, tree, shifted)


def _query(idx, starts, extras, limit, method, samples, limits, tree, shifted):
    result = {}
    for s in starts:
        end = s+limit
        if idx.first < s or idx.last >= end:
            for d in extras:
                result[s, d] = None
            continue
        lo = max(0, idx.last-s+1)
        if method == "tree":
            held = min(end, tree.first_failure(s, samples[s-1] if s else 0))
        for d in extras:
            if method == "prefix":
                fail = _prefix(samples, limits, s, d, end)
            elif d in shifted and held >= s+d:
                fail = min(end, shifted[d][s+d])
            else:
                fail = held
            result[s, d] = (lo, fail-s) if lo <= fail-s else None
    return result
