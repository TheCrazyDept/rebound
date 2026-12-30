# Which missing part is worth checking?

[REBOUND](README.md) · [Guide](USAGE.md) · [Count bounds](PROOF.md) · [Fixed request](ESSENTIAL.md) · [Short explanations](INFLUENCE.md)

Use `influence(runs, duration=60, recovery=1)` from `influence.py` on a short block described in PROOF.md. The units, edge convention and event definition are identical. Include the whole block between two confirmed recoveries unless explicitly analysing a clipped recording. Taking a convenient slice around one gap could change whether an episode qualifies. Offsets are zero-based within this input. Add the block start offset for the equivalent recording position.

The input can have up to 12 unresolved units among at most 512 total units. Larger inputs raise ValueError. The limits apply to this diagnostic only. The compressed count calculation handles much larger windows. Do not use a different cadence merely to get past the limit.

## Two distinct questions

1. **What information could prove that the usual split count is wrong?** The split benchmark classifies every unresolved unit as non-low. For above or below, the diagnostic reports the fewest specific classifications that force a strictly greater or smaller count no matter how the remaining positions turn out. The list of fixes gives one possible proof, with the still-attainable minimum and maximum. Equal-length proofs are resolved in chronological list order, H before L. A null answer means no such proof exists.
2. **Without knowing values, which single missing interval would definitely narrow the count range if recovered?** The request considers every contiguous subinterval lying wholly inside one gap. Choose the one that reduces count width the most even in its worst possible reply, then the shortest interval, then the earliest. Start is inclusive, stop exclusive. A null answer means there is no guaranteed narrowing from any such interval. A helpful reply could still narrow the range. This is an offline data-quality priority under the assumption that every requested classification can actually be recovered. It does not imply that a recoverable archive exists.

A proof can involve distinct areas of the same recording, unlike a request. Never show a proposed proof as if it came from the recording. The request deliberately has no expected classifications. Neither calculation gives a probability or a recommendation for care.

**Software fixture only.** Consider the letters L??L with duration two and recovery one. Split gives zero. Learning that the first unknown is L forces one, irrespective of the second. However, a request for that first unit could return H. Both zero and one would then remain possible. Asking for both units reduces count width from one to zero for every possible reply. For L?L?L under the same rules, neither individual gap guarantees narrowing. Returning no request is correct.

## Exact calculation

Enumerate every binary completion in chronological lexicographic order. The table stores discrete episode counts. It splits the binary word at every r consecutive non-lows and discards leading and trailing non-lows in each piece before checking its length. The extrema and two uniform fillings must match the compressed algorithm or the diagnostic stops.

For each desired inequality, mark satisfying completions in a bitset. At each position the first half of the bitset corresponds to H and the second to L. Fixing H or L costs one and restricts to that half. Leaving the position unresolved costs zero and requires the same subsequent proof to work in both halves, so the admissible suffixes are their intersection. A full bitset needs no more fixes. An empty bitset is infeasible. The three choices exhaust the possibilities. Induction on remaining positions proves that choosing the shortest feasible result is exact. The conditional count bounds are recalculated over all complete histories agreeing with the proof.

For the blinded request, group all completions by what the queried interval would return. For each possible reply, find its highest count minus its lowest. The largest such difference is the residual worst-case width. An interval can be abandoned early once this width already exceeds the best achieved elsewhere, because including further completions cannot shrink any reply group's range.

With k unresolved units there are 2 to the power k completions. The proof recursion has at most three choices per level. The blinded search considers at most k(k+1)/2 intervals. Use this only for explanation of a short, selected block.

## Checks

Run `python3 -B test_influence.py` next to the component. Independent literal enumeration checked 9,837 short input/setting combinations, all ternary sequences from length zero to six and duration and recovery each one through three. The reference tries every possible partial proof and every interval with all of its replies. It also checks explicit refusal and an input exactly at both limits. These are software fixtures only.

[Next — Run the examples →](USAGE.md) · [The research evidence](research/audit.md)
