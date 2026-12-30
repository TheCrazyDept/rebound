# Which missing positions must a fixed export resolve?

[REBOUND](README.md) · [Guide](USAGE.md) · [Count bounds](PROOF.md) · [Fixed request](ESSENTIAL.md) · [Short explanations](INFLUENCE.md)

`essential(runs, duration=60)` returns a list of sorted, merged, half-open intervals. These are exactly the unresolved positions needed to guarantee the **unrestricted number of uninterrupted qualifying runs** is known, no matter which binary answers a second source returns. This applies only to the strict definition, where a single non-low ends a run. Use the same finite-window and equal-unit conventions as PROOF.md. It does not guarantee timing, identities, durations, support from observed lows, or counts using a different recovery rule.

A fixed request is selected before any of the answers are seen. An adaptive process can sometimes stop earlier after seeing specific answers. Re-exporting cannot restore information that was never available. The result concerns the binary recorded stream, not physiology outside that model.

## Why these positions are necessary and sufficient

A missing position is essential if some pair of compatible completions differing only there yields a different count. Omitting this position from a fixed request gives identical replies for that pair. Therefore every fixed request guaranteeing an exact count must include every essential position.

Conversely, two completions matching at all essential positions can be transformed into one another by flipping the other positions one at a time. None of these flips can change the count, by the definition of a non-essential position. Thus the essential set suffices. It is the unique smallest fixed request in units. The intervals describe which units are needed. If exporting the enclosing range costs less than many small reads, a researcher may ask for additional units without losing this guarantee.

## Linear-time rule on compressed input

Split at each known H, leaving independent blocks of L and ?. A block of length n less than the minimum qualifying duration m cannot contain a qualifying run. In a longer block, consider an unresolved position i, measured from zero.

Suppose i is assigned H. Let a and b be the consecutive low lengths immediately to its left and right. Changing i to L removes the two neighbouring counts, if present, and adds the count for length a + 1 + b. There are exactly two ways to change the total.

- Both a and b are at least m. The flip merges two qualifying runs into one.
- Both are shorter than m, but a + 1 + b reaches m. The flip creates one qualifying run.

For m ≤ i < n − m, classifying every other unresolved position as low establishes the first case, so every interior unresolved position is essential.

For i < m, the left run cannot qualify, and its largest possible length is i. To witness the second case it always helps to use this full left length. Classify all unresolved positions to the left as low. The right run must terminate at an index q with i < q ≤ n. That termination can be another unresolved position assigned H, or the right edge q = n. Its length is q − i − 1. The second case is now equivalent to m ≤ q ≤ i + m. Let p be the earliest unresolved index at least m, defaulting to n. Such a termination exists if and only if i ≥ p − m. Thus the only positions to discard from the left are those strictly before min(m, p − m).

The right edge has the same rule applied in reverse. When edge regions overlap, every overlapping position has both sides shorter than m, and a full all-low block reaches m. The overlap therefore remains essential under both tests. Intersect the remaining interval with the original unresolved positions. A forward and reverse search through compressed intervals suffices. Time is linear in input runs, with no loop over the duration or the length of a gap. Scratch storage is proportional to the largest block in runs, plus output.

## Software-only examples

In the short word `L?LL?L` with m = 2, the middle LL always qualifies and neither flank has room for another qualifying run plus a separator. No gap is essential. With m = 4, both unknown positions are essential. With m = 60, two 60-unit low runs separated by one unknown require exactly that one unit to be resolved. The unknown can join two runs or keep them apart.

Use `REBOUND_EXHAUSTIVE=1 python3 -B test_essential.py` to compare to literal one-position flips over all ternary words of length 0 to 9 and durations from 1 to one more than the word length. For each input the test additionally checks that every possible return pattern on the proposed set determines exactly one count. These are tests of a discrete claim without patient data.

[Next — Short explanations →](INFLUENCE.md) · [The research evidence](research/audit.md)
