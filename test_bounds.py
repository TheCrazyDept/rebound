"""Independent exhaustive mathematical fixtures. No patient observations."""
from itertools import groupby, product
import os
import time
import unittest

try:
    from .bounds import bounds, uncertain_blocks, witness, witness_plan
except ImportError:
    from bounds import bounds, uncertain_blocks, witness, witness_plan


def runs(word):
    return [(k, len(list(group))) for k, group in groupby(word)]


def completions(word):
    for assignment in product('LH', repeat=word.count('?')):
        replacements = iter(assignment)
        yield ''.join(next(replacements) if x == '?' else x for x in word)


def literal(word, assignment, m, r):
    # Independent definition using distances between successive low indices.
    groups = []
    for i, state in enumerate(assignment):
        if state == 'L':
            if not groups or i - groups[-1][-1] > r:
                groups.append([])
            groups[-1].append(i)
    qualified = [idx for idx in groups if idx[-1] - idx[0] + 1 >= m]
    anchored = [idx for idx in qualified if any(word[i] == 'L' for i in idx)]
    return len(qualified), len(anchored)


class CountTests(unittest.TestCase):
    def test_exhaustive(self):
        # Default is a short local smoke test, REBOUND_EXHAUSTIVE=1 checks
        # every ternary word of length 0 to 8 for fifteen duration pairs.
        extended = os.environ.get("REBOUND_EXHAUSTIVE") == "1"
        cases = assignments = witnesses = 0
        started = time.process_time()
        for n in range(9 if extended else 6):
            for w in product('LH?', repeat=n):
                word = ''.join(w)
                variants = list(completions(word))
                for m, r in product(range(1, 6), range(1, 4)):
                    data = [literal(word, v, m, r) for v in variants]
                    any_counts, observed = map(set, zip(*data))
                    lo, hi, supported = min(any_counts), max(any_counts), max(observed)
                    expected = {'min': lo, 'max': hi, 'supported_max': supported,
                                'bridge': data[0][0], 'split': data[-1][0]}
                    xs = runs(word)
                    self.assertEqual(bounds(iter(xs), m, r), expected, (word, m, r))
                    self.assertEqual(any_counts, set(range(lo, hi + 1)))
                    self.assertEqual(observed, set(range(lo, supported + 1)))
                    for mode, want in expected.items():
                        v = ''.join(s * n for s, n in witness(xs, mode, m, r))
                        self.assertIn(v, variants, (word, m, r, mode))
                        all_hits, supported_hits = literal(word, v, m, r)
                        self.assertEqual(all_hits, want, (word, m, r, mode, v))
                        if mode == 'supported_max':
                            self.assertEqual(supported_hits, want, (word, m, r, mode, v))
                        witnesses += 1
                    cases += 1
                    assignments += len(variants)
        print('Checked', cases, 'cases,', assignments, 'complete words and',
              witnesses, 'witnesses in', round(time.process_time()-started, 3), 'CPU seconds')

    def test_uniform_fills_can_both_miss(self):
        self.assertEqual(bounds(runs('LL?LLHL?'), 2, 1),
                         dict(min=1, max=3, supported_max=3, split=2, bridge=2))

    def test_huge_gap(self):
        n = 10**15
        self.assertEqual(bounds([('?', n)]),
                         dict(min=0, max=(n+1)//61, supported_max=0, split=0, bridge=1))
        tokens = list(witness_plan([('?', n)], 'max'))
        self.assertLessEqual(len(tokens), 3)
        self.assertEqual(sum(k*sum(t for _, t in pair) for k, pair in tokens), n)

    def test_boundaries(self):
        self.assertEqual(bounds([('L', 59)])['max'], 0)
        self.assertEqual(bounds([('L', 60)])['min'], 1)
        self.assertEqual(bounds([('L', 59), ('H', 4)], 60, 5)['max'], 0)
        self.assertEqual(bounds([('L', 59), ('H', 4), ('L', 1)], 60, 5)['min'], 1)
        self.assertEqual(bounds([('L', 59), ('H', 5), ('L', 1)], 60, 5)['max'], 0)
        # Fragmented input chunks must not affect recovery saturation.
        xs = [(c, 1) for c in '?HHHLL?HHHL?']
        blocks = list(uncertain_blocks(xs, 2, 3))
        self.assertEqual([(b['start'], b['stop'], b['left_edge'], b['right_edge'])
                          for b in blocks], [(0,1,True,False), (4,7,False,False),
                                             (10,12,False,True)])
        self.assertEqual([b['missing'] for b in blocks], [1, 1, 1])
        self.assertEqual([b['observed_low'] for b in blocks], [0, 2, 1])
        for b in blocks:
            segment = xs[b['start']:b['stop']]
            for key, value in bounds(segment, 2, 3).items():
                self.assertEqual(b[key], value)

    def test_empty_and_invalid(self):
        self.assertEqual(bounds([]), dict(min=0, max=0, supported_max=0, split=0, bridge=0))
        for bad in (0, -1, 2.0, '1', None, True):
            with self.assertRaises(ValueError):
                bounds([('L', bad)])
            with self.assertRaises(ValueError):
                bounds([], duration=bad)
            with self.assertRaises(ValueError):
                bounds([], recovery=bad)
        with self.assertRaises(ValueError):
            bounds([('X', 3)])
        with self.assertRaises(ValueError):
            list(witness([], 'unrecognised'))


if __name__ == '__main__':
    unittest.main()
