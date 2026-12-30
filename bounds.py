"""Exact finite-window counts for a discrete threshold stream, standard library only.

Each input (state, seconds) marks an uninterrupted interval. L means observed low,
H means observed non-low and ? is unresolved. Unknown seconds vary independently.
Duration spans the first through last low *inside* the window, inclusive.
A recovery requires consecutive non-lows. Nothing is inferred beyond either edge.
Counterfactual witnesses demonstrate feasible classifications, never new readings.
"""
from operator import index


def _positive(value):
    if isinstance(value, bool):
        raise ValueError("expected a positive integer number of seconds")
    try:
        n = index(value)
    except TypeError:
        raise ValueError("expected a positive integer number of seconds") from None
    if n < 1:
        raise ValueError("expected a positive integer number of seconds")
    return n


def _coalesce(runs):
    last, length = None, 0
    for state, n in runs:
        if state not in ("L", "H", "?"):
            raise ValueError("state must be L, H or ?")
        if last is not None and state != last:
            yield last, length
            length = 0
        last, length = state, length + _positive(n)
    if last is not None:
        yield last, length


def _chunks(runs, r):
    # A fixed recovery decouples its two neighbours for every completion.
    start, length, xs = 0, 0, []
    for state, n in _coalesce(runs):
        if state == "H" and n >= r:
            yield start, xs, n
            start += length + n
            length, xs = 0, []
        else:
            xs.append((state, n))
            length += n
    if xs:
        yield start, xs, 0


def _uniform(xs, m, r, fill):
    count = span = gap = 0
    for state, n in xs:
        if state == "L" or (state == "?" and fill == "L"):
            span += gap + n
            gap = 0
        elif span:
            gap += n
            if gap >= r:
                count += span >= m
                span = gap = 0
    return count + (span >= m)


def _maximum(xs, m, r, supported, plan=None):
    # Reach the first possible qualifying low, then take the first possible
    # separating recovery. A shorter failed separation stays inside the event.
    left = sum(n for s, n in xs if s == "L") if supported else 0
    count = elapsed = gap = 0
    qualified = seen = False
    for s, n in xs:
        while n:
            if s == "L":
                seen = True
                left -= n
                state, take = "L", n
            elif s == "H":
                state, take = "H", n
            elif qualified:
                state, take = "H", min(n, r - gap)
            elif supported and not seen:
                # Use the possible prefix if a known low remains. Otherwise
                # close with non-lows, avoiding an entirely unsupported run.
                state, take = ("L" if left else "H"), n
            elif not supported and elapsed == 0 and n >= m + r:
                times, n = divmod(n, m + r)
                count += times
                if plan is not None:
                    plan.append((times, (("L", m), ("H", r))))
                continue
            else:
                # A high can take elapsed time past m, but only another low
                # can qualify an episode measured through its last low.
                state, take = "L", min(n, max(1, m - elapsed))
            if plan is not None:
                plan.append((1, ((state, take),)))
            n -= take
            if state == "L":
                elapsed += take
                gap = 0
                if not qualified and elapsed >= m and (seen or not supported):
                    count += 1
                    qualified = True
            elif elapsed:
                gap += take
                elapsed += take
                if gap >= r:
                    elapsed = gap = 0
                    qualified = seen = False
    return count


def _counts(xs, m, r):
    split = _uniform(xs, m, r, "H")
    if not any(s == "?" for s, _ in xs):
        return dict.fromkeys(("min", "max", "supported_max", "split", "bridge"), split)
    return {"min": int(split > 0), "max": _maximum(xs, m, r, False),
            "supported_max": _maximum(xs, m, r, True), "split": split,
            "bridge": _uniform(xs, m, r, "L")}


def bounds(runs, duration=60, recovery=1):
    """Count episodes across all compatible completions in the supplied window.

    min/max are attainable extrema. supported_max requires at least one observed
    low per counted episode. split/bridge fill every unknown with H/L, respectively.
    bridge can count wholly unobserved runs. Neither fill guarantees an extremum.
    """
    m, r = _positive(duration), _positive(recovery)
    result = dict.fromkeys(("min", "max", "supported_max", "split", "bridge"), 0)
    for _, xs, _ in _chunks(runs, r):
        if xs:
            for key, value in _counts(xs, m, r).items():
                result[key] += value
    return result


def uncertain_blocks(runs, duration=60, recovery=1):
    """Yield each block containing '?' even when its count cannot change.

    start and stop are half-open offsets in seconds, excluding bounding known
    recoveries. Edge flags indicate a missing exterior recovery in the window.
    """
    m, r = _positive(duration), _positive(recovery)
    for start, xs, separator in _chunks(runs, r):
        missing = sum(n for s, n in xs if s == "?")
        if missing:
            yield dict(start=start, stop=start + sum(n for _, n in xs),
                       missing=missing, observed_low=sum(n for s, n in xs if s == "L"),
                       left_edge=start == 0, right_edge=separator == 0,
                       **_counts(xs, m, r))


def witness_plan(runs, mode="min", duration=60, recovery=1):
    """Counterfactual proof only. Yield (repeat_count, tuple_of_binary_runs).

    A very long unknown stretch can give millions of alternating runs. Repeated
    patterns stay compressed here. Never substitute this plan for measurements.
    """
    m, r = _positive(duration), _positive(recovery)
    if mode not in ("min", "max", "supported_max", "split", "bridge"):
        raise ValueError("unrecognised witness mode")
    for _, xs, separator in _chunks(runs, r):
        if mode in ("max", "supported_max"):
            plan = []
            _maximum(xs, m, r, mode == "supported_max", plan)
            yield from plan
        else:
            join = mode == "bridge" or (mode == "min" and _uniform(xs, m, r, "H") > 0)
            fill = "L" if join else "H"
            for s, n in xs:
                yield 1, ((fill if s == "?" else s, n),)
        if separator:
            yield 1, (("H", separator),)


def witness(runs, mode="min", duration=60, recovery=1):
    """Lazily emit (L or H, seconds) for a mathematical witness, not a recording."""
    def parts():
        for repeats, pattern in witness_plan(runs, mode, duration, recovery):
            for _ in range(repeats):
                yield from pattern
    yield from _coalesce(parts())
