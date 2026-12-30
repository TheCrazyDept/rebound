"""Exhaustive symbolic checks on mathematical fixtures, with no patient data."""
from itertools import product
import os
import time
import unittest

try:
    from .essential import essential
    from .test_bounds import runs, completions
except ImportError:
    from essential import essential
    from test_bounds import runs, completions


def brute(word, m):
    # A position is relevant exactly when a single-bit flip can change output.
    values = {x: sum(len(g) >= m for g in x.split('H')) for x in completions(word)}
    result = set()
    for x, count in values.items():
        for i, v in enumerate(word):
            if v == '?' and x[i] == 'H':
                if count != values[x[:i] + 'L' + x[i+1:]]:
                    result.add(i)
    return result, values


class EssentialTests(unittest.TestCase):
    def test_exhaustive(self):
        limit = 9 if os.environ.get('REBOUND_EXHAUSTIVE') == '1' else 6
        t0 = time.process_time()
        cases = full = comparisons = 0
        for n in range(limit+1):
            for pattern in product('LH?', repeat=n):
                word = ''.join(pattern)
                for m in range(1, n+2):
                    expected, values = brute(word, m)
                    windows = essential(runs(word), m)
                    self.assertTrue(all(a < b for a, b in windows))
                    self.assertTrue(all(b < c for (_, b), (c, _) in zip(windows, windows[1:])))
                    got = [i for a, b in windows for i in range(a, b)]
                    self.assertEqual(got, sorted(expected), (word, m, windows))
                    # Sufficiency under all possible replies from this fixed set.
                    replies = {}
                    for x, value in values.items():
                        reply = tuple(x[i] for i in got)
                        self.assertEqual(replies.setdefault(reply, value), value)
                    cases += 1
                    full += len(values)
                    comparisons += (len(values) * word.count('?')) // 2
        print('Checked', cases, 'setting/word pairs,', full, 'complete words,',
              comparisons, 'single-position flips in', round(time.process_time()-t0, 3),
              'CPU seconds')

    def test_structural(self):
        self.assertEqual(essential([('L', 60),('?', 1),('L', 60)]), [(60,61)])
        self.assertEqual(essential([('?', 1),('L', 60)]), [])
        self.assertEqual(essential([('L', 59),('?', 1)]), [(59,60)])
        self.assertEqual(essential([('H',10),('?',4),('?',4),('H',1)], 8), [(10,18)])
        self.assertEqual(essential(runs('L?LL?L'), 2), [])
        self.assertEqual(essential(runs('L?LL?L'), 4), [(1,2),(4,5)])

    def test_huge_durations(self):
        m = 10**15
        self.assertEqual(essential([('?',m-1)],m),[])
        self.assertEqual(essential([('?',m)],m),[(0,m)])
        self.assertEqual(essential([('?',m**2)],m),[(0,m**2)])
        self.assertEqual(essential([('?',m),('L',m**2),('?',m)],m),[])
        self.assertEqual(essential([('L',m),('?',m**2),('L',m)],m),
                         [(m,m+m**2)])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            essential([], 0)
        with self.assertRaises(ValueError):
            essential([('O',5)])
        with self.assertRaises(ValueError):
            essential([('?',-1)])


if __name__ == '__main__':
    unittest.main()
