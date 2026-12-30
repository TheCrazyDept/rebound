"""Sensitivity to the restricted completion model. No input other than abstract runs
is needed by restricted(). Independent constant-gap check.
"""
from operator import index


def _blocks(runs):
    # Known non-lows divide the task. Merge adjacent ? units before branching.
    block = []
    for s, n in runs:
        if s not in ('L', 'H', '?') or isinstance(n, bool) or index(n) < 1:
            raise ValueError('expected L H or ? and an integer length >= 1')
        if s == 'H':
            if block:
                yield block
                block = []
        elif block and s == block[-1][0]:
            block[-1] = (s, block[-1][1] + index(n))
        else:
            block.append((s, index(n)))
    if block:
        yield block


def _extremes(block, m):
    # The open run is described by its length capped at m and whether it has
    # a measured low. Keep extrema of closed counts for each reachable state.
    dp = {(0, False): (0, 0)}
    for s, n in block:
        nxt = {}
        for (length, touched), (a, b) in dp.items():
            state = (min(length + n, m), touched or s == 'L')
            la, hb = nxt.get(state, (a, b))
            nxt[state] = (min(la, a), max(hb, b))
            if s == '?':
                # Choose this entire gap non-low, closing any previous low run.
                valid = int(touched and length == m)
                la, hb = nxt.get((0, False), (a + valid, b + valid))
                nxt[0, False] = (min(la, a + valid), max(hb, b + valid))
        dp = nxt
    return (min(a + int(v and u == m) for (u, v), (a, _) in dp.items()),
            max(b + int(v and u == m) for (u, v), (_, b) in dp.items()))


def restricted(runs, duration=60):
    """Exact strict count range for a different, explicitly restricted question.

    Each contiguous unknown interval is independently *entirely* low or non-low.
    Each counted run must include a measured low. Recovery is one non-low unit.
    split and bridge use global uniform non-low and low respectively with that
    same inclusion rule. block_min and block_max permit a separate uniform
    choice in each region delimited by measured non-lows. Clipped at the edges.
    """
    if isinstance(duration, bool) or index(duration) < 1:
        raise ValueError('expected a positive integer duration')
    m = index(duration)
    low = high = split = bridge = block_min = block_max = 0
    for block in _blocks(runs):
        if len(block) == 1:
            s, n = block[0]
            if n < m or s == '?':
                continue
            a = b = k = 1
        else:
            if sum(n for _, n in block) < m:
                continue
            k = sum(s == 'L' and n >= m for s, n in block)
            a, b = _extremes(block, m)
        low += a
        high += b
        split += k
        bridge += 1
        block_min += min(k, 1)
        block_max += max(k, 1)
    return dict(min=low, max=high, split=split, bridge=bridge,
                block_min=block_min, block_max=block_max)


def exhaustive():
    from itertools import product, groupby
    cases = 0
    for n in range(9):
        for raw in product('LH?', repeat=n):
            gaps = sum(s == '?' for s, _ in groupby(raw))
            for m in (1, 2, 3, 6):
                answers = []
                for fills in product('HL', repeat=gaps):
                    it = iter(fills)
                    length = count = 0
                    touched = False
                    for s, group in groupby(raw + ('H',)):
                        if s == 'L' or (s == '?' and next(it) == 'L'):
                            length += len(list(group))
                            touched = touched or s == 'L'
                        else:
                            count += int(touched and length >= m)
                            length = 0
                            touched = False
                    answers.append(count)
                out = restricted([(s, 1) for s in raw], m)
                assert [out[x] for x in ('min','max','split','bridge')] == [
                    min(answers), max(answers), answers[0], answers[-1]]
                assert out['min'] <= out['block_min'] <= out['block_max'] <= out['max']
                cases += 1
    return cases


