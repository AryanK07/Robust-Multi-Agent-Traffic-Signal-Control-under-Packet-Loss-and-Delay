"""Exact matching with a shared healthy mismatch index and a replay comparator."""

from dataclasses import dataclass

from .partition import Burst, Frame, accepts
from .study import NOMINAL

ARMS = ("exhaustive", "nominal", "onset", "replay", "atlas")


@dataclass
class Index:
    trace: list[Frame]

    def __post_init__(self):
        if not self.trace:
            raise ValueError("empty trace")
        errors = [t for t, f in enumerate(self.trace) if accepts(f, f.sample) != f.switched]
        self.first = errors[0] if errors else len(self.trace)
        self.last = errors[-1] if errors else -1

    def agrees(self, t, start, extra):
        source = max(start - 1, t - extra) if extra else start - 1
        sample = self.trace[source].sample if source >= 0 else 0
        f = self.trace[t]
        return accepts(f, sample) == f.switched

    def replay(self, case: Burst) -> bool:
        """Replay only affected decisions, checking the healthy complement in O(1)."""
        end = case.start + case.length
        if end > len(self.trace):
            raise ValueError("window outside trace")
        if self.first < case.start or self.last >= end:
            return False
        for t in range(case.start, end):
            if not self.agrees(t, case.start, case.extra):
                return False
        return True

    def band(self, start: int, extra: int, limit: int):
        Burst(start, limit, extra)
        if start + limit > len(self.trace):
            raise ValueError("window outside trace")
        if self.first < start or self.last >= start + limit:
            return None
        lo = max(0, self.last - start + 1)
        for t in range(start, start + limit):
            if not self.agrees(t, start, extra):
                return (lo, t - start) if t - start >= lo else None
        return lo, limit


def matches(trace, groups, replay=False):
    """Expand sparse, positive-length groups. Members need not be sorted."""
    index = Index(trace)
    hits, bounds = set(), {}
    for (s, d), cases in groups.items():
        if replay:
            hits.update(c for c in cases if index.replay(c))
        else:
            band = index.band(s, d, max(c.length for c in cases))
            bounds[s, d] = band
            if band:
                hits.update(c for c in cases if band[0] <= c.length <= band[1])
    return hits, bounds


def group(cases):
    groups = {}
    for c in cases:
        groups.setdefault((c.start, c.extra), []).append(c)
    return groups


def execute(arm, cases, simulate):
    """Return assignments, physical records and certificates without an oracle."""
    if arm not in ARMS or not cases or any(c.length == 0 for c in cases):
        raise ValueError("invalid arm or grid")
    pending = set(cases)
    order = iter(sorted(pending))
    owners, records, certificates = {}, {}, {}
    rep = NOMINAL
    while pending:
        trace, records[rep] = simulate(rep)
        if arm == "exhaustive" or (arm == "nominal" and rep != NOMINAL):
            hits = {rep} if rep != NOMINAL else set()
        else:
            scope = pending
            if arm == "onset" and rep != NOMINAL:
                scope = {c for c in pending if (c.start, c.extra) == (rep.start, rep.extra)}
            hits, certificates[rep] = matches(trace, group(scope), arm == "replay")
        if rep != NOMINAL and rep not in hits:
            raise RuntimeError("representative failed self-match")
        owners.update(dict.fromkeys(hits, rep))
        pending -= hits
        if pending:
            rep = next(c for c in order if c in pending)
    return owners, records, certificates
