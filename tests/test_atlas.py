from itertools import product

import pytest

from traffic_control.atlas.partition import Burst, Frame, cover, interval, accepts


def direct(samples, burst):
    # Independent delivery calendar, including same-time deliveries and old packets.
    arrivals = {}
    for tick, count in enumerate(samples):
        affected = burst.start <= tick < burst.start + burst.length
        if affected and not burst.extra:
            continue
        at = tick + burst.extra if affected else tick
        arrivals.setdefault(at, []).append((tick, count))
    latest = (-1, 0)
    for tick in range(len(samples)):
        latest = max([latest, *arrivals.get(tick, [])])
        yield latest[1]


def test_every_inverse_interval_matches_independent_packet_calendar():
    for samples in product((0, 2), repeat=5):
        for start in range(3):
            for extra in (0, 1, 3, 8):
                outcomes = []
                for length in range(4):
                    delivered = direct(samples, Burst(start, length, extra))
                    outcomes.append(tuple(i != 1 and x > 1 for i, x in enumerate(delivered)))
                for actions in set(outcomes):
                    trace = [Frame(1, 0, True, i != 1, x, actions[i]) for i, x in enumerate(samples)]
                    band = interval(trace, start, extra, 3)
                    expected = {i for i, result in enumerate(outcomes) if result == actions}
                    assert set(range(band[0], band[1]+1)) == expected


def test_partition_reuses_changed_traces_in_feedback_loop():
    def simulate(case):
        # Sender samples depend on earlier accepted actions.
        frames, values, phase = [], [], True
        for t in range(10):
            values.append((t + int(phase)) % 3)
            count = list(direct(values, case))[-1]
            inputs = (1, 0, phase, t % 3 != 1, values[-1])
            switch = accepts(Frame(*inputs, False), count)
            frames.append(Frame(*inputs, switch))
            phase ^= switch
        return frames

    grid = [Burst(t, n, d) for t in range(5) for n in range(1, 6) for d in (0, 2)]
    owners, certificates = cover(grid, simulate)
    assert 1 < len(certificates) < len(grid)
    assert len(certificates) == len({tuple(simulate(c)) for c in [*grid, Burst(0, 0, 0)]})
    for case in grid:
        assert simulate(case) == simulate(owners[case])


def test_invalid_cases_and_inconsistent_simulator_fail_closed():
    with pytest.raises(ValueError):
        Burst(0, -1, 0)
    with pytest.raises(ValueError):
        interval([Frame(0, 0, True, True, 0, False)], 0, 2, 2)
    with pytest.raises(RuntimeError):
        cover([Burst(0, 1, 0)], lambda _: [Frame(0, 0, True, False, 0, True)])
