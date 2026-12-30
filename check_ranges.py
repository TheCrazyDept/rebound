"""Reproducible comparison for REBOUND 0.1.0. Standard Python 3.10+.
Run: python3 -I -B check_ranges.py /path/to/rebound.pyz
Use only your own trusted copy of the archive. This script imports its code.
No infant data, clinical advice, network calls or external dependencies.
All generated sequences are abstract software tests. They have no prevalence meaning.

Question: how much code does a team already holding a clean, regular, discretised
L/H/? sequence need to calculate exact minimum and maximum episode counts?
This short competitor implements the strict counting idea in REBOUND/PROOF.md
in a different form, NOT an independent priority claim or existing market rival.

One H ends a run. Every ? can independently be L or H. Count only within the
window. For each block between known Hs the minimum is one if a mandatory
run survives, else zero. Filling the entire block low achieves one whenever
necessary. For the maximum, after reaching m lows take the earliest available
separator. Any later separator leaves no more room in the suffix. Repeat.
This version expands the grid, unlike REBOUND's compressed implementation.
It does not validate the data, handle longer recovery, return proofs, choose
the smallest retrieval set or process replies.
"""
from itertools import product, groupby
from pathlib import Path
from random import Random
import sys

def simple(word, m):
    lo = hi = 0
    for part in word.split('H'):
        lo += 'L' * m in part
        start = 0
        while start + m <= len(part):
            hi += 1
            stop = part.find('?', start + m)
            if stop == -1:
                break
            start = stop + 1
    return lo, hi

def literal(word, m):
    # Directly count in every fully resolved stream.
    missing = [j for j,v in enumerate(word) if v == '?']
    a = list(word)
    values = []
    for bits in product('HL', repeat=len(missing)):
        for j, v in zip(missing, bits):
            a[j] = v
        values.append(sum(len(r) >= m for r in ''.join(a).split('H')))
    return (min(values), max(values)), len(values)

def encode(word):
    return [(s, sum(1 for _ in g)) for s,g in groupby(word)]

def check(word, m, *, exhaustive):
    expected = simple(word, m)
    r = bounds(encode(word), duration=m, recovery=1)
    actual = r['min'], r['max']
    if actual != expected:
        raise RuntimeError((word[:200], m, actual, expected))
    if exhaustive:
        ground, completions = literal(word,m)
        if ground != expected:
            raise RuntimeError((word[:200], m, expected, ground))
        return completions
    return 0

def main():
    cases = completions = 0
    for n in range(1,9):
        for symbols in product('HL?',repeat=n):
            word = ''.join(symbols)
            for m in range(1,n+2):
                completions += check(word,m,exhaustive=True)
                cases += 1
    print('Small input and duration pairs:', cases, 'literal completions:', completions)
    rng = Random(34004)
    long_checks = 0
    for step in (1,2,4,10):
        for i in range(100):
            n = 86400 // step
            chunks, size = [],0
            while size < n:
                length = rng.choice([1,2,3,6,10,15,30,59,60,61,90,120,240,480])
                chunks.append(rng.choice('HHHLL?') * length)
                size += length
            word = ''.join(chunks)[:n]
            for duration in (60,61):
                check(word,(duration+step-1)//step,exhaustive=False)
                long_checks += 1
    print('Day-length mathematical checks:',long_checks)
    # One block. Both uniform fills, even by block, give exactly one.
    # If gap 1 is H and gap 2 is L there are two. Grid of 4 seconds.
    word = 'L'*15 + '?' + 'L'*7 + '?' + 'L'*7
    info = analyse(encode(word),step=4,duration=60)
    print('Four-second example. Counts:',info['counts'],'request:',info['request'])
    if simple(word,15) != (1,2) or info['request'] != [(60,64),(92,96)]:
        raise RuntimeError('Unexpected result')
    # Constructed software challenge, not a measured infant or a trial result.
    # Two ambiguous blocks. The first ? can separate one known long run from a
    # second one formed by letting the second ? join the two short fragments.
    bins_per_day = 86400 // 4
    day_a = (word + 'H' + word).ljust(bins_per_day, 'H')
    day_b = ('L'*15 + 'H') * 3
    day_b = day_b.ljust(bins_per_day, 'H')
    a,b = [analyse(encode(d),step=4,duration=60) for d in (day_a,day_b)]
    res = compare(a,b)
    print('A:', a['counts'], 'per-region:', a['restricted'])
    print('B:', b['counts'], 'B minus A:', res['all'])
    print('Coverage A (%):', 100 * (1 - a['missing_seconds']/86400))
    print('Fixed request in seconds:', a['request'])
    if (res['all']['min'],res['all']['max']) != (-1,1):
        raise RuntimeError('Day comparison failed')
    for d in [day_a,day_b]:
        check(d,15,exhaustive=True)
    # One response pattern from the finite set. No numerical saturation imputed.
    possible = day_a.replace('?', '{}').format('H','L','H','L')
    if literal(possible,15)[0] != (4,4):
        raise RuntimeError('Counterexample failed')
    print('All compared ranges matched. No estimates of clinical utility or actual archive costs.')

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Supply one path to your trusted rebound.pyz')
    archive = Path(sys.argv[1]).resolve(strict=True)
    sys.path.insert(0,str(archive))
    from rebound import analyse, compare, VERSION
    from bounds import bounds
    print('REBOUND version',VERSION)
    main()
