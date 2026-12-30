# What the missing parts can change

[REBOUND](README.md) · [Guide](USAGE.md) · [Count bounds](PROOF.md) · [Fixed request](ESSENTIAL.md) · [Short explanations](INFLUENCE.md)

This is a discrete counting argument. It makes no assumptions about likely physiology, care, averaging or the probability of a missing reading. A feasible completion means a binary sequence allowed by this model. No missing reading is recovered.

## Definitions

The recording is a finite sequence of equal time units. L means a recorded value below a chosen threshold, H a recorded value at or above it and ? an unresolved unit. Every ? can take either binary classification independently. A run-length pair gives one state and a positive integer number of units. Known time gaps must appear explicitly. Removing them from the clock silently joins events. Use one stream per infant and per prespecified continuous analysis window.

The default unit in `bounds.py` is a second. For indivisible two-second bins, supply lengths in bins, use 30 bins for one minute and a minimum of one bin for a one-reading recovery. Multiply returned offsets by two to recover seconds. Use ceiling division to translate minimum physical durations into integer bins. Giving two independent unresolved seconds for a missing two-second bin is a less restrictive model. The exactness statement is relative to the chosen units.

A completed episode groups consecutive low positions whose distances are at most r, where r is the required number of consecutive non-low units for recovery. A gap of r or more non-low units separates episodes. An episode qualifies when its last low minus its first low plus one is at least m units. Short interruptions inside the episode count toward elapsed duration. Leading and trailing non-lows do not. For r = 1 this is the ordinary uninterrupted run of lows.

Count within the supplied window only, clipped at both edges. An edge fragment with m observed consecutive lows qualifies within the window even if its true onset or ending is outside. A shorter fragment need not imply a short episode outside the window. A left or right edge flag means a block lacks a bounding observed recovery on that side. Never call the outside of a truncated recording a known recovery. Do not add counts across arbitrary cuts in an infant's recording. A shared episode could be counted twice, or expire in neither piece.

## Why the counts are exact

Separate the stream at each run of r or more fixed H units. Each resulting block can be handled independently since that recovery survives every completion. Adjacent H pieces received in separate input chunks are coalesced before cutting.

**Minimum.** Assign all unresolved units H. If no episode in this block qualifies, zero is feasible. If any episode qualifies, its recorded lows stay connected in every completion. Changing an H to L can join or lengthen that episode, never split it. At least one qualifies. Assigning every unresolved unit L joins all lows in this block since there is no fixed recovery inside. Thus one qualifies in this case. This proves the minimum and provides its witness.

**Maximum.** Within a block, take the earliest possible low and find the earliest possible qualifying last low. For the supported maximum require at least one fixed L anywhere in the counted span. Assigning unresolved units L up to that point is feasible because there is no fixed recovery inside the block. From the qualifying low onward, choose the earliest stretch of r consecutive H or ? units as a separator. Any intervening stretch shorter than r is allowed within the episode. If there is no such separator, one episode is the most the block can contain.

Any completion with a first counted episode must reach its qualifying low no earlier than this construction. Before a second counted episode it needs a separator ending at least as late as the one chosen. After the earliest separator the remaining suffix therefore includes all of the opportunities available to that completion. A leading unused prefix of the suffix can extend its first later event or contain additional events, without erasing any of them. Induction proves maximality for the unrestricted and observed-low-supported counts. The supported witness ends any tail with no remaining observed low using H so it introduces no entirely unsupported qualifying event.

**Attainment.** Independent blocks permit the minima to be attained together, and separately the maxima. All integers between those endpoints are also possible. Changing one binary unit from H to L can connect at most the nearest cluster on each side. At most two qualifying episodes become one, or one new qualifying episode appears. The count changes by at most one. Travel between two completions one changed unit at a time. This applies separately to the supported count. Different totals for different definitions or durations may need different completions. Subtracting their independently maximised and minimised totals gives an outer bound only when they share the same unknown stream.

## How to use the kernel

- `bounds(runs, duration=60, recovery=1)` gives min, max, supported_max, split and bridge. The supported maximum counts only qualifying episodes touching at least one known L, without claiming that every other episode is impossible. Its lower endpoint is the same min. Split treats every unknown as H, bridge treats every unknown as L, even when an entire gap had no observed low.
- `uncertain_blocks(runs, duration=60, recovery=1)` emits the same five counts and half-open start and stop offsets, unresolved and observed-low amounts and the two edge flags. It includes blocks where the count is fixed despite missing input. Exact counts alone do not fix event identities, times or durations.
- `witness_plan(runs, mode="min", duration=60, recovery=1)` emits a repeat count and tuple of binary runs per compressed instruction. `witness` accepts the same arguments and emits adjacent runs coalesced. A mode is one of the five result keys. These are counterfactual proof certificates, not measured data or imputed physiological values. A witness can be re-counted with the same m and r. Retain the original observation mask for support checks.
- Runtime for counts and compressed certificates is linear in input runs. Memory is proportional to the largest block in runs. For a long unresolved interval, whole repetitions of m low units and r non-low units are handled by integer division. Expanding a witness can take much longer, proportional to the number of alternating output runs.

**Software fixture only.** Use m = 2 and r = 1 on the abstract word `LL?LLHL?`. The two uniform assumptions each give two. Making only the first unknown L gives one, while making only the second L gives three. Agreement between the uniform assumptions does not certify the count.

## Verification and scope

Run `python3 -B test_bounds.py` for compact checks or `REBOUND_EXHAUSTIVE=1 python3 -B test_bounds.py` for all ternary words of length 0 through 8 crossed with m = 1 through 5 and r = 1 through 3. A separate brute-force counter groups literal low indices. The expanded suite passed 147,615 input/setting combinations, 1,310,715 complete classifications and 738,075 witnesses. It also tested edge cases, fragmented runs, malformed inputs and a gap of 10 to the power 15 units without expanding the gap. None of these tests is patient evidence.

This argument specialises established streams-with-gaps and finite-state reasoning. [Leucker et al., 2019](https://doi.org/10.1007/978-3-030-32079-9_16) address propagation of imprecise events and gaps. [Demassey et al., 2006](https://hanalog.ca/wp-content/uploads/2016/09/DPR_CostReg.pdf) give a general framework for sequence constraints and costs. Neither reference is a clinical validation. No priority claim is made for the counting theorem or implementation. Clinical use and treatment decisions are outside scope.

[Next — Minimum fixed request →](ESSENTIAL.md) · [The research evidence](research/audit.md)
