"""Smallest fixed audit of missing units guaranteeing a strict point count.

Only for recovery=1. An event is an uninterrupted low run of at least m units
inside the finite window. Every unresolved unit can independently be L or H.
This is about recorded binary classifications, never clinical care.
"""
try:
    from .bounds import _coalesce, _positive
except ImportError:
    from bounds import _coalesce, _positive


def _trim(n, m, gaps):
    # First unknown at offset >= m, or a virtual non-low at the right edge.
    pivot = next((max(a, m) for a, b in gaps if b > m), n)
    return min(m, pivot - m)


def _block(start, n, gaps, m):
    if n < m or not gaps:
        return
    left = _trim(n, m, gaps)
    right = n - _trim(n, m, ((n-b, n-a) for a, b in reversed(gaps)))
    for a, b in gaps:
        lo, hi = max(left, a), min(right, b)
        if lo < hi:
            yield start + lo, start + hi


def essential(runs, duration=60):
    """Return sorted half-open (start, stop) ranges of essential unresolved units.

    Recovering all of these positions guarantees the exact unrestricted count
    whatever their classifications, provided they can be resolved. No smaller
    fixed set has that guarantee. This only applies to the strict recovery
    definition. It does not guarantee event times, identities or durations.
    Offsets and duration use the same discrete units as the input lengths.
    """
    m = _positive(duration)
    start = n = 0
    gaps = []
    result = []
    for state, length in _coalesce(runs):
        if state == 'H':
            result.extend(_block(start, n, gaps, m))
            start += n + length
            n = 0
            gaps = []
        else:
            if state == '?':
                gaps.append((n, n + length))
            n += length
    result.extend(_block(start, n, gaps, m))
    return result
