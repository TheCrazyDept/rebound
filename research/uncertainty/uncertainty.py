"""REBOUND. Exact partial-identification bounds for two reset rules.

Each hour has a binary crossing shared by both rules. -1 means either binary
value is possible. All counts are *in the query slice*. The algorithm never
picks a preferred imputation or assigns a probability to a completion.
Only the Python standard library is required.
"""

from functools import lru_cache
from operator import index


def _integer(v, label):
    try:
        return index(v)
    except TypeError as exc:
        raise ValueError(f"{label} must be an integer") from exc


def _prior_states(stream, start, cap, prefix):
    """Possible lengths of the zero run immediately before the slice.

    A previous 1 need only be sought in the last cap cells. For each unknown
    considered as the last 1, all cells after it can be zero. A definite 1
    stops the search. If we exhaust the available history without a 1, either
    we know the rule is off or the omitted prehistory can supply the last 1.
    """
    d = min(start, cap)
    for k in range(d):
        x = stream[start - 1 - k]
        if x != 0:
            yield k
        if x == 1:
            return
    if prefix == "off":
        yield cap
    else:
        yield from range(d, cap + 1)


@lru_cache(maxsize=2048)
def _add_flags(support, flags):
    """Bit i of support encodes one attainable four-bit outcome i.

    Every prior outcome i becomes (i OR flags). This bitset has at most 16
    members even when millions of different completions reach the same state.
    """
    out = 0
    while support:
        bit = support & -support
        out |= 1 << ((bit.bit_length() - 1) | flags)
        support ^= bit
    return out


def _update(dest, q_new, prev, flags, fa, fb):
    """Merge extrema and attainable flag outcomes at one successor state."""
    # The paired difference is an objective in its own right. Subtracting
    # marginal extrema can incorrectly combine two incompatible histories.
    da = prev[0] + fa
    ua = prev[1] + fa
    db = prev[2] + fb
    ub = prev[3] + fb
    dd = prev[4] + (fa - fb)
    ud = prev[5] + (fa - fb)
    support = _add_flags(prev[6], flags) if flags else prev[6]
    cur = dest.get(q_new)
    if cur is None:
        dest[q_new] = [da, ua, db, ub, dd, ud, support]
    else:
        if da < cur[0]:
            cur[0] = da
        if ua > cur[1]:
            cur[1] = ua
        if db < cur[2]:
            cur[2] = db
        if ub > cur[3]:
            cur[3] = ub
        if dd < cur[4]:
            cur[4] = dd
        if ud > cur[5]:
            cur[5] = ud
        cur[6] |= support


def _event_bounds(outcomes, offset):
    left = [v[offset] for v in outcomes]
    right = [v[offset + 1] for v in outcomes]
    difference = [x - y for x, y in zip(left, right)]
    return tuple((min(v), max(v)) for v in (left, right, difference))


def bounds(stream, start=0, stop=None, resets=(8, 24), prefix="unknown"):
    """Get sharp count and event bounds on [start, stop).

    stream: one integer per consecutive hour. 1 is a crossing, 0 is a
        known noncrossing and -1 is unobserved. Keep gaps as -1 cells.
    resets: ordered positive integer durations (A, B), in hours.
    prefix: 'off' assumes both rules are inactive before stream[0].
        'unknown' permits all histories over the preceding max(A, B) cells.
        Prefix cells and stream[:start] affect state but are never counted.

    Rule R is active at t iff there is a 1 in [t-R+1, t]. A fresh prompt
    is issued iff t is a 1 and there are no 1s in [t-R, t-1].

    Returns a dict. counts, active and fresh each contain
    ((min_A, max_A), (min_B, max_B), (min_A_minus_B, max_A_minus_B)).
    active and fresh refer to existence anywhere in the query (0 or 1).
    outcomes gives all attainable tuples (active_A, active_B, fresh_A,
    fresh_B), each an any-in-slice indicator. Bounds are individually sharp.
    Different objectives may have different extremising completions.
    """
    try:
        raw_a, raw_b = resets
    except (TypeError, ValueError) as exc:
        raise ValueError("resets must contain exactly two positive integers") from exc
    if isinstance(raw_a, bool) or isinstance(raw_b, bool):
        raise ValueError("reset durations must be positive integers")
    ra, rb = _integer(raw_a, "reset A"), _integer(raw_b, "reset B")
    if min(ra, rb) < 1:
        raise ValueError("reset durations must be positive integers")
    if prefix not in ("unknown", "off"):
        raise ValueError("prefix must be 'unknown' or 'off'")
    try:
        cells = tuple(_integer(x, "each crossing") for x in stream)
    except TypeError as exc:
        raise ValueError("stream must be a one-dimensional sequence of integers") from exc
    if any(x not in (-1, 0, 1) for x in cells):
        raise ValueError("crossings must be -1, 0 or 1")
    start = _integer(start, "start")
    stop = len(cells) if stop is None else _integer(stop, "stop")
    if not 0 <= start <= stop <= len(cells):
        raise ValueError("require 0 <= start <= stop <= len(stream)")

    # q = number of consecutive zeroes preceding the current cell, capped
    # at max(ra, rb). Both rules are driven by one and the same q.
    cap = max(ra, rb)
    initial = (0, 0, 0, 0, 0, 0, 1)
    states = {q: initial for q in _prior_states(cells, start, cap, prefix)}
    for t in range(start, stop):
        x = cells[t]
        dest = {}
        for q, rec in states.items():
            if x != 1:
                nq = q + 1 if q < cap else cap
                flags = (nq < ra) | ((nq < rb) << 1)
                _update(dest, nq, rec, flags, 0, 0)
            if x != 0:
                fa, fb = q >= ra, q >= rb
                flags = 3 | (fa << 2) | (fb << 3)
                _update(dest, 0, rec, flags, fa, fb)
        states = dest

    counts = tuple((min(v[k] for v in states.values()),
                    max(v[k + 1] for v in states.values())) for k in (0, 2, 4))
    support = 0
    for rec in states.values():
        support |= rec[6]
    outcomes = tuple(sorted(tuple((m >> bit) & 1 for bit in range(4))
                            for m in range(16) if support & (1 << m)))
    return {"counts": counts,
            "active": _event_bounds(outcomes, 0),
            "fresh": _event_bounds(outcomes, 2),
            "outcomes": outcomes}

# Pair index 2*a + b. A higher risk threshold permits only 00, 01, 11.
_ORDERS = {"a_higher": 0b1011, "a_lower": 0b1101, "equal": 0b1001}
_A_CELL = {-1: 0b1111, 0: 0b0011, 1: 0b1100}
_B_CELL = {-1: 0b1111, 0: 0b0101, 1: 0b1010}


@lru_cache(maxsize=16)
def _nested_machine(ra, rb):
    """Precompute legal transitions for each pair of capped zero-run lengths."""
    # State identifier is unambiguous even when the limits differ.
    off = ra * (rb + 1) + rb
    paths = []
    for state in range(off + 1):
        qa, qb = divmod(state, rb + 1)
        possible = []
        for pair in range(4):
            xa, xb = divmod(pair, 2)
            na = 0 if xa else min(qa + 1, ra)
            nb = 0 if xb else min(qb + 1, rb)
            fresh_a = xa and qa == ra
            fresh_b = xb and qb == rb
            flags = ((na < ra) | ((nb < rb) << 1) |
                     (fresh_a << 2) | (fresh_b << 3))
            possible.append((na * (rb + 1) + nb, flags))
        paths.append(possible)
    table = {}
    for mask in {a & b & o for a in _A_CELL.values() for b in _B_CELL.values()
                 for o in _ORDERS.values()} - {0}:
        indices = [k for k in range(4) if mask & (1 << k)]
        table[mask] = tuple(tuple(row[k] for k in indices) for row in paths)
    # Unknown prehistory must itself respect threshold nesting. Advance the
    # all-off state for exactly cap latent cells. No flag credit before start.
    initial = {}
    for mask in _ORDERS.values():
        states = {off}
        trans = table[mask]
        for _ in range(max(ra, rb)):
            states = {dst for s in states for dst, _ in trans[s]}
        initial[mask] = tuple(sorted(states))
    return off, initial, table


def nested_bounds(stream_a, stream_b, start=0, stop=None, resets=(8, 24),
                  prefix="unknown", *, order="a_higher"):
    """Sharp any-active and any-fresh bounds under two nested thresholds.

    Both streams specify binary crossings from the same score. Use -1 for
    unknown coordinates. For order='a_higher', the possible (A,B) cells are
    (0,0), (0,1), (1,1). For 'a_lower' replace (0,1) by (1,0). For 'equal',
    only (0,0) or (1,1) is possible. Partial observations restrict those
    choices. An inconsistent observed pair raises ValueError.

    Prefix and [start, stop) have exactly the meaning in bounds(). Returns
    the same active, fresh and outcomes fields. It does not compute counts.
    Assumes no extra time-series, score-support or policy constraints beyond
    the supplied order and observed coordinates.
    """
    if order not in _ORDERS:
        raise ValueError("order must be 'a_higher', 'a_lower' or 'equal'")
    allowed = _ORDERS[order]
    try:
        raw_a, raw_b = resets
    except (TypeError, ValueError) as exc:
        raise ValueError("resets must contain exactly two positive integers") from exc
    if isinstance(raw_a, bool) or isinstance(raw_b, bool):
        raise ValueError("reset durations must be positive integers")
    ra, rb = _integer(raw_a, "reset A"), _integer(raw_b, "reset B")
    if min(ra, rb) < 1:
        raise ValueError("reset durations must be positive integers")
    if prefix not in ("unknown", "off"):
        raise ValueError("prefix must be 'unknown' or 'off'")
    try:
        a = tuple(_A_CELL[_integer(x, "crossing A")] for x in stream_a)
        b = tuple(_B_CELL[_integer(x, "crossing B")] for x in stream_b)
    except (TypeError, KeyError) as exc:
        raise ValueError("streams require integers -1, 0 or 1") from exc
    if len(a) != len(b):
        raise ValueError("streams must have identical lengths")
    start = _integer(start, "start")
    stop = len(a) if stop is None else _integer(stop, "stop")
    if not 0 <= start <= stop <= len(a):
        raise ValueError("require 0 <= start <= stop <= len(stream)")
    masks = tuple(x & y & allowed for x, y in zip(a, b))
    if 0 in masks:
        raise ValueError("observed crossing pair violates threshold order")

    off, initial, table = _nested_machine(ra, rb)
    cap = max(ra, rb)
    prior = {off} if prefix == "off" or start >= cap else set(initial[allowed])
    for t in range(max(0, start - cap), start):
        transitions = table[masks[t]]
        prior = {dst for q in prior for dst, _ in transitions[q]}
    states = dict.fromkeys(prior, 1)
    for t in range(start, stop):
        transitions = table[masks[t]]
        nxt = {}
        for q, support in states.items():
            for target, flags in transitions[q]:
                advanced = _add_flags(support, flags) if flags else support
                nxt[target] = nxt.get(target, 0) | advanced
        states = nxt
    support = 0
    for flagset in states.values():
        support |= flagset
    outcomes = tuple(sorted(tuple((m >> bit) & 1 for bit in range(4))
                            for m in range(16) if support & (1 << m)))
    return {"active": _event_bounds(outcomes, 0),
            "fresh": _event_bounds(outcomes, 2),
            "outcomes": outcomes}
