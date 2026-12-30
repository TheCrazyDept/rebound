"""Short-block logical certificates and a separate blinded audit request.

Use only for offline sensitivity analysis. Counterfactual classifications are
never measurements, recovery predictions or instructions to alter care.
"""
from functools import lru_cache
from itertools import product

try:
    from .bounds import _coalesce, _positive, bounds
except ImportError:
    from bounds import _coalesce, _positive, bounds


MAX_UNKNOWN = 12
MAX_UNITS = 512


def _read(runs):
    word = []
    missing = total = 0
    for state, n in _coalesce(runs):
        total += n
        missing += n if state == '?' else 0
        if total > MAX_UNITS or missing > MAX_UNKNOWN:
            raise ValueError("influence analysis allows at most 512 total units "
                             "and 12 unresolved units per block")
        word.append(state * n)
    return ''.join(word)


def _table(word, m, r):
    # Unknowns in time order are bits from most to least significant.
    # H is 0 and L is 1. No numeric samples are filled or predicted.
    parts = word.split('?')
    sep = 'H' * min(r, len(word) + 1)
    result = []
    for choices in product('HL', repeat=len(parts) - 1):
        binary = parts[0] + ''.join(c + part for c, part in zip(choices, parts[1:]))
        result.append(sum(len(z.strip('H')) >= m for z in binary.split(sep)))
    return result


def _certificate(values, positions, above):
    k = len(positions)
    target = values[0]
    valid = sum(1 << i for i, v in enumerate(values)
                if (v > target if above else v < target))

    @lru_cache(maxsize=None)
    def solve(i, bits):
        # A solution must work for every completion of all free bits.
        if bits == 0:
            return None
        size = 1 << (k - i)
        if bits == (1 << size) - 1:
            return ()
        high = bits & ((1 << (size // 2)) - 1)
        low = bits >> (size // 2)
        options = []
        free = solve(i + 1, high & low)
        if free is not None:
            options.append(free)
        for state, side in (('H', high), ('L', low)):
            child = solve(i + 1, side)
            if child is not None:
                options.append(((i, state),) + child)
        return min(options, key=lambda x: (len(x), x))

    solution = solve(0, valid)
    solve.cache_clear()
    if solution is None:
        return None
    mask = sum(1 << (k - 1 - i) for i, _ in solution)
    wanted = sum(1 << (k - 1 - i) for i, state in solution if state == 'L')
    compatible = [v for j, v in enumerate(values) if (j & mask) == wanted]
    return dict(units=len(solution), fixes=[[positions[i], s] for i, s in solution],
                min=min(compatible), max=max(compatible))


def _request(values, positions):
    # Blind choice. No favourable answer is assumed. Every requested interval
    # lies entirely inside one unresolved stretch of the input.
    width = max(values) - min(values)
    best = (width, 0, 0)
    k = len(positions)
    for i, start in enumerate(positions):
        for j in range(i, k):
            if positions[j] != start + (j - i):
                break
            n = j - i + 1
            ranges = {}
            mask = ((1 << n) - 1) << (k - 1 - j)
            worst = 0
            for idx, value in enumerate(values):
                reply = idx & mask
                lo, hi = ranges.get(reply, (value, value))
                if value < lo:
                    lo = value
                elif value > hi:
                    hi = value
                ranges[reply] = lo, hi
                worst = max(worst, hi - lo)
                if worst > best[0]:
                    break
            best = min(best, (worst, n, start))
    worst, n, start = best
    if worst == width:
        return None
    return dict(start=start, stop=start + n, worst_width=worst,
                guaranteed_reduction=width - worst)


def influence(runs, duration=60, recovery=1):
    """Exact tests on one finite window with at most 12 unknown and 512 total units.

    above/below give the fewest specific counterfactual classifications forcing
    a count strictly above/below split despite every remaining unknown. None
    means impossible. Fixes are [offset, L or H], sorted chronologically.

    request is a separate decision before any recovered information is seen.
    It gives a wholly unresolved half-open interval [start, stop) maximising
    guaranteed reduction of the count range, then shortest, then earliest.
    None means no such interval guarantees improvement. The guarantee assumes
    all requested units can be resolved. All offsets are local to this input.
    """
    m, r = _positive(duration), _positive(recovery)
    word = _read(runs)
    positions = [i for i, s in enumerate(word) if s == '?']
    expected = bounds(((x, 1) for x in word), m, r)
    out = {key: expected[key] for key in ('min', 'max', 'split', 'bridge')}
    out.update(missing=len(positions), above=None, below=None, request=None)
    if out['min'] == out['max']:
        return out
    values = _table(word, m, r)
    if (min(values), max(values), values[0], values[-1]) != (
            out['min'], out['max'], out['split'], out['bridge']):
        raise RuntimeError('disagreement between exhaustive and compressed counts')
    out.update(above=_certificate(values, positions, True),
               below=_certificate(values, positions, False),
               request=_request(values, positions))
    return out
