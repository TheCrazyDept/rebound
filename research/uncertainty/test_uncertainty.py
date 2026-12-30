"""Deterministic synthetic cross-checks. No patient data, predictions or scores."""
from functools import lru_cache
from itertools import product
from time import perf_counter
import unittest

try:
    from .uncertainty import bounds, nested_bounds
except ImportError:
    from uncertainty import bounds, nested_bounds


@lru_cache(maxsize=250000)
def direct(binary, r, start, stop):
    """Independent definition by slicing completed history. No state machine."""
    count = sum(binary[t] == 1 and sum(binary[t-r:t]) == 0 for t in range(start, stop))
    active = int(any(sum(binary[t-r+1:t+1]) > 0 for t in range(start, stop)))
    return count, active


def oracle(completions, start, stop, resets):
    """Enumerate every latent stream, then take extrema of paired statistics."""
    ra, rb = resets
    observed = set()
    counts = set()
    for a, b in completions:
        ca, aa = direct(a, ra, start, stop)
        cb, ab = direct(b, rb, start, stop)
        counts.add((ca, cb))
        observed.add((aa, ab, int(ca > 0), int(cb > 0)))
    def pairs(items):
        triples = [(x,y,x-y) for x,y in items]
        return tuple((min(t),max(t)) for t in zip(*triples))
    return dict(counts=pairs(counts), outcomes=tuple(sorted(observed)),
                active=pairs((x,y) for x,y,_,_ in observed),
                fresh=pairs((x,y) for _,_,x,y in observed))


def all_slices(n):
    return [(i,j) for i in range(n+1) for j in range(i,n+1)]


def complete_equal(pattern, cap, prefix):
    choices = [(0,1) if prefix=='unknown' else (0,)] * cap
    choices += [(0,1) if x==-1 else (x,) for x in pattern]
    return [(b,b) for b in product(*choices)]


def legal_pairs(order):
    allpairs = [(0,0),(0,1),(1,0),(1,1)]
    return [(a,b) for a,b in allpairs if a==b or
            (order=='a_higher' and a<b) or (order=='a_lower' and a>b)]


def compatible(observed, allowed):
    return [(a,b) for a,b in allowed if observed[0] in (-1,a) and observed[1] in (-1,b)]


def complete_nested(observed, cap, prefix, order):
    allowed = legal_pairs(order)
    choices = [allowed if prefix=='unknown' else [(0,0)]] * cap
    choices += [compatible(z,allowed) for z in observed]
    return [tuple(zip(*bits)) for bits in product(*choices)]


class VerifyBounds(unittest.TestCase):
    def test_shared_exhaustive(self):
        comparisons = 0
        for ra,rb in ((1,1),(1,2),(2,1),(1,3),(3,2),(2,3),(3,3)):
            cap=max(ra,rb)
            for n in range(6):
                for xs in product((-1,0,1), repeat=n):
                    for prefix in ('off','unknown'):
                        pairs=complete_equal(xs, cap, prefix)
                        for i,j in all_slices(n):
                            expect=oracle(pairs,i+cap,j+cap,(ra,rb))
                            result=bounds(xs,i,j,(ra,rb),prefix)
                            self.assertEqual(result,expect,(xs,i,j,ra,rb,prefix))
                            comparisons+=1
        print('Exhaustive shared comparisons:',comparisons,flush=True)

    def test_nested_exhaustive(self):
        comparisons = 0
        for order in ('a_higher','a_lower','equal'):
            legal=legal_pairs(order)
            observations=[z for z in product((-1,0,1),repeat=2) if compatible(z,legal)]
            for ra,rb in ((1,1),(1,2),(3,2),(2,3)):
                cap=max(ra,rb)
                for n in range(4):
                    for symbols in product(observations,repeat=n):
                        xs=tuple(x for x,y in symbols)
                        ys=tuple(y for x,y in symbols)
                        for prefix in ('off','unknown'):
                            pairs=complete_nested(symbols,cap,prefix,order)
                            for i,j in all_slices(n):
                                expect=oracle(pairs,i+cap,j+cap,(ra,rb))
                                del expect['counts']
                                result=nested_bounds(xs,ys,i,j,(ra,rb),prefix,order=order)
                                self.assertEqual(result,expect,(xs,ys,i,j,ra,rb,prefix,order))
                                comparisons+=1
        print('Exhaustive nested comparisons:',comparisons,flush=True)

    def test_boundary_and_same_completion(self):
        # If the last unknown follows 24 observed zeroes, both issue a fresh
        # prompt together or neither does. Individually both range [0,1].
        z=bounds([0]*24+[-1],24,25)
        self.assertEqual(z['counts'],((0,1),(0,1),(0,0)))
        self.assertEqual(z['outcomes'], ((0,0,0,0),(1,1,1,1)))
        # R cells between the two trigger cells are necessary for a repeat.
        for r in (1,2,8,24):
            for gaps in (r-1,r,r+1):
                z=bounds([1]+[0]*gaps+[1],resets=(r,r),prefix='off')
                c=1+int(gaps>=r)
                self.assertEqual(z['counts'],((c,c),(c,c),(0,0)))
        # A crossing 8 hours earlier is outside the 8-hour active interval,
        # but is still checked when deciding whether a new prompt can start.
        self.assertEqual(bounds([1]+[0]*8,8,9)['active'][2],(-1,-1))
        self.assertEqual(bounds([1]+[0]*7+[1],8,9)['fresh'][0],(0,0))
        self.assertEqual(bounds([1]+[0]*8+[1],9,10)['fresh'][2],(1,1))
        # All prehistory is irrelevant following both reset periods of zeroes.
        x=([0]*24+[1,-1,0,1,0])
        self.assertEqual(bounds(x,24,prefix='unknown'),bounds(x,24,prefix='off'))
        # Missing cells in the query cannot erase a known fresh event.
        self.assertEqual(bounds([1,-1,1],prefix='off')['fresh'][:2],((1,1),(1,1)))

    def test_full_reset_lengths(self):
        # Brute force only the bounded number of unknown cells in 96 hours.
        cap=24;resets=(8,24)
        comparisons=0
        for order in ('a_lower','a_higher','equal'):
            legal=legal_pairs(order)
            for phase in (0,1,2):
                seq=[(0,0)]*96
                for i in (0,7,8,24,33,51,76,84,95):seq[i]=legal[(i+phase)%len(legal)]
                for i in (1,16,25,42,72,88):seq[i]=(-1,-1)
                a,b=zip(*seq)
                pairs=complete_nested(seq,cap,'off',order)
                for i,j in ((0,96),(24,96),(72,96),(25,73),(7,25),(95,96),(96,96)):
                    expected=oracle(pairs,i+cap,j+cap,resets)
                    if order=='equal':self.assertEqual(bounds(a,i,j,resets,'off'),expected)
                    del expected['counts']
                    self.assertEqual(nested_bounds(a,b,i,j,resets,'off',order=order),expected)
                    comparisons+=1
        print('96-hour nested comparisons:',comparisons,flush=True)
        for i,j in ((0,96),(24,96),(72,96)):
            x=[-1]*96
            expected=bounds(x,i,j)
            self.assertEqual(expected['counts'][0],(0,(j-i+8)//9))
            self.assertEqual(expected['counts'][1],(0,(j-i+24)//25))
            self.assertGreaterEqual(expected['counts'][2][0],0)
            self.assertLessEqual(expected['active'][2][1],0)
            self.assertGreaterEqual(expected['fresh'][2][0],0)
            del expected['counts']
            self.assertEqual(nested_bounds(x,x,i,j,order='equal'),expected)

    def test_validation(self):
        invalid=[
            lambda: bounds([0,1,2]), lambda: bounds([0.0]),
            lambda: bounds([1],-1,1), lambda: bounds([0],1,0),
            lambda: bounds([],stop=1), lambda: bounds([],prefix='clear'),
            lambda: bounds([],resets=(0,1)), lambda: bounds([],resets=(1,2,3)),
            lambda: nested_bounds([1],[0],order='a_higher'),
            lambda: nested_bounds([0],[1],order='a_lower'),
            lambda: nested_bounds([1],[0],order='equal'),
            lambda: nested_bounds([1],[]), lambda: nested_bounds([2],[-1]),
            lambda: nested_bounds([0],[0],order='wrong'),
            lambda: nested_bounds([],[],resets=(0,2)),
        ]
        for thunk in invalid:
            with self.assertRaises(ValueError):thunk()


if __name__=='__main__':
    unittest.main(verbosity=2)
