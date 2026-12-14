"""Trace inversion for one fresh integer packet per tick and latest-generation wins."""

from dataclasses import dataclass
from typing import Callable, Iterable


@dataclass(frozen=True, order=True)
class Burst:
    start: int
    length: int
    extra: int  # 0 denotes loss, positive denotes added transit ticks

    def __post_init__(self):
        if any(type(x) is not int or x < 0 for x in (self.start, self.length, self.extra)):
            raise ValueError("burst parameters must be nonnegative integer ticks")


@dataclass(frozen=True)
class Frame:
    """Receiver inputs before the decision, sender sample and actual accepted switch."""
    main_queue: int
    side_queue: int
    main_green: bool
    eligible: bool
    sample: int
    switched: bool


def request(frame: Frame, count: int) -> bool:
    """Downstream-adjusted queue comparison. Keep the current green on ties."""
    pressure = frame.main_queue - count - frame.side_queue
    return pressure < 0 if frame.main_green else pressure > 0


def accepts(frame: Frame, count: int) -> bool:
    return frame.eligible and request(frame, count)


def interval(trace: list[Frame], start: int, extra: int, limit: int,
             decide: Callable[[Frame, int], bool] = accepts) -> tuple[int, int] | None:
    """Inclusive set of matching lengths in 0..limit, or None if empty.

    Before onset and after recovery the healthy sample must work. Inside
    the burst the latest delivered sample under continued impairment must work.
    A comparator may depend on current observations and timers, never on
    the recorded outcome, rejected requests or previous messages.
    """
    Burst(start, limit, extra)
    if not trace or start + limit > len(trace):
        raise ValueError("window outside trace")
    lo, hi = 0, limit
    for t, frame in enumerate(trace):
        offset = t - start
        if decide(frame, frame.sample) != frame.switched:
            if offset < 0 or offset >= limit:
                return None
            lo = offset + 1
        if 0 <= offset < limit:
            source = max(start - 1, t - extra) if extra else start - 1
            held = trace[source].sample if source >= 0 else 0
            if decide(frame, held) != frame.switched:
                hi = min(hi, offset)
        if lo > hi:
            return None
    return lo, hi


def cover(cases: Iterable[Burst], simulate: Callable[[Burst], list[Frame]]):
    """Run nominal first, then the first uncovered case. Never use oracle labels."""
    nominal = Burst(0, 0, 0)
    remaining = set(cases)
    if not remaining or any(not c.length for c in remaining):
        raise ValueError("provide a nonempty grid of positive durations")
    windows = {}
    for c in remaining:
        key = c.start, c.extra
        windows[key] = max(windows.get(key, 0), c.length)
    owner, certificates = {}, []
    representative = nominal
    while remaining:
        trace = simulate(representative)
        bounds = {key: interval(trace, *key, limit) for key, limit in windows.items()}
        hits = set()
        for case in remaining:
            band = bounds[case.start, case.extra]
            if band and band[0] <= case.length <= band[1]:
                hits.add(case)
                owner[case] = representative
        if representative != nominal and representative not in hits:
            raise RuntimeError("simulation violates its own certificate")
        certificates.append((representative, bounds))
        remaining -= hits
        if remaining:
            representative = min(remaining)
    return owner, certificates
