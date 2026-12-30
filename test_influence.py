"""Finite software fixtures only. No infant measurements or clinical endpoints."""
from itertools import product
import time
import unittest

try:
    from .influence import influence
    from .test_bounds import runs, completions, literal
except ImportError:
    from influence import influence
    from test_bounds import runs, completions, literal


def brute(word, m, r):
    labels = [(v, literal(word, v, m, r)[0]) for v in completions(word)]
    split = literal(word, word.replace('?', 'H'), m, r)[0]
    width = max(y for _, y in labels) - min(y for _, y in labels)
    missing = [i for i, c in enumerate(word) if c == '?']
    certs = {'above': [], 'below': []}
    # Enumerate fixed classifications and recheck each surviving completion.
    for guess in product('?HL', repeat=len(missing)):
        chosen = [[i, x] for i, x in zip(missing, guess) if x != '?']
        possible = [y for v, y in labels if all(v[i] == x for i, x in chosen)]
        lo, hi = min(possible), max(possible)
        if lo > split or hi < split:
            certs['above' if lo > split else 'below'].append(
                dict(units=len(chosen), fixes=chosen, min=lo, max=hi))
    answers = {k: min(v, key=lambda x: (x['units'], x['fixes']), default=None)
               for k, v in certs.items()}
    # Check every wholly unknown interval by grouping literal reply strings.
    choices = []
    for start in missing:
        for end in range(start+1, len(word)+1):
            if word[end-1] != '?':
                break
            replies = {}
            for v, y in labels:
                replies.setdefault(v[start:end], set()).add(y)
            worst = max(max(s) - min(s) for s in replies.values())
            if worst < width:
                choices.append((worst, end-start, start))
    answers['request'] = None
    if choices:
        worst, span, a = min(choices)
        answers['request'] = dict(start=a, stop=a+span, worst_width=worst,
                                  guaranteed_reduction=width-worst)
    return answers


class CertificateTests(unittest.TestCase):
    def test_exhaustive(self):
        t0 = time.process_time()
        nchecks = 0
        for n in range(7):
            for pattern in product('LH?', repeat=n):
                word = ''.join(pattern)
                for m, r in product((1, 2, 3), repeat=2):
                    result = influence(runs(word), m, r)
                    for k, expected in brute(word, m, r).items():
                        self.assertEqual(result[k], expected, (k, word, m, r))
                    nchecks += 1
        print('Checked', nchecks, 'short certificate and blind request problems in',
              round(time.process_time()-t0, 3), 'CPU seconds')

    def test_one_bin_may_prove_without_guaranteeing(self):
        result = influence(runs('L??L'), 2)
        self.assertEqual(result['above']['units'], 1)
        self.assertEqual(result['request']['stop'] - result['request']['start'], 2)
        self.assertIsNone(result['below'])
        self.assertIsNone(influence(runs('L?L?L'), 2)['request'])

    def test_limits(self):
        with self.assertRaises(ValueError):
            influence([('?',13)])
        with self.assertRaises(ValueError):
            influence([('L',500),('H',13)])
        with self.assertRaises(ValueError):
            influence([('?',10**15)])
        stress = influence([('L',250),('?',12),('L',250)])
        self.assertEqual(stress['below']['units'], 12)
        self.assertEqual(stress['request']['worst_width'], 0)


if __name__ == '__main__':
    unittest.main()
