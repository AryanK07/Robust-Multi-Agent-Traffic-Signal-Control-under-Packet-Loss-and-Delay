"""Within one onset and mode, locate all class boundaries on the longest rollout."""

from .partition import Burst, Frame, accepts


def duration_cuts(trace: list[Frame], longest: Burst) -> tuple[int, ...]:
    """Return lengths k at which k and k+1 first differ at tick start+k.

    The caller supplies an actual rollout with the specified longest burst.
    This check verifies its recorded decisions, not the plant or the absence
    of hidden controller state. A cut labels a boundary, not a traffic outcome.
    """
    start, length, delay = longest.start, longest.length, longest.extra
    if not trace or start + length > len(trace):
        raise ValueError("window outside trace")
    cuts = []
    for t, f in enumerate(trace):
        healthy = accepts(f, f.sample)
        expected = healthy
        if start <= t < start + length:
            src = max(start-1, t-delay) if delay else start-1
            expected = accepts(f, trace[src].sample if src >= 0 else 0)
            if expected != healthy:
                cuts.append(t-start)
        if expected != f.switched:
            raise ValueError(f"inconsistent action at tick {t}")
    return tuple(cuts)
