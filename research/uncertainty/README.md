# REBOUND · Exact uncertainty bounds for hourly notification rules

[REBOUND](../../README.md) · [Warning policies](../alerts.md) · [Continue the work](../../CONTINUE.md)

This is a preserved research component from the virtual NICU, separate from the oxygen release. The source and tests are unchanged. Run the examples from this directory with Python 3.10 or newer. No installation is needed. For research only. Never use the results to control clinical alarms.

## Why share a missing history?

Suppose the last 24 hours were low. The next hour is missing and the following hour is high. If the missing hour was high, the prompt came then. Otherwise it came in the following hour. Both rules must have prompted somewhere in those two hours, even though we cannot specify when.

```python
from uncertainty import bounds

result = bounds([0] * 24 + [-1, 1], start=24, stop=26, resets=(8, 24), prefix="unknown")
assert result["fresh"] == ((1, 1), (1, 1), (0, 0))
```

This standalone Python module uses only the standard library and contains no patient records. It answers what a specified binary notification rule **could** have done across all completions of missing hourly crossings. It does not assign probabilities, reconstruct measurements or infer a clinical response.

## Inputs and outputs

```python
from uncertainty import bounds, nested_bounds

r = bounds([0] * 24 + [-1], start=24, stop=25, resets=(8, 24), prefix="unknown")
assert r["counts"] == ((0, 1), (0, 1), (0, 0))
assert r["outcomes"] == ((0, 0, 0, 0), (1, 1, 1, 1))

s = nested_bounds([0] * 24 + [-1], [0] * 24 + [-1], start=24, stop=25,
                  resets=(8, 24), prefix="unknown", order="a_higher")
assert s["fresh"][2] == (-1, 0)
```

Each position is a consecutive hour. Use 1 for a score meeting the crossing criterion in that hour, 0 for an observed score below it and −1 for unknown. Each qualifying hour counts as a crossing even during persistent elevation. Use a half-open query [start, stop). The default is the whole input. Pre-query cells establish state and earn no credit.

* `prefix="off"` means both rules are initially off immediately before input hour 0. `prefix="unknown"` allows every compatible preceding history, including an off start. This applies at the beginning of the **input**, even if the query begins later.
* `bounds` uses a single stream shared by both reset rules. `nested_bounds` accepts two streams generated from the same score at fixed, possibly different thresholds. `order="a_higher"` allows pairs 00, 01 and 11. `"a_lower"` allows 00, 10 and 11. `"equal"` allows 00 and 11. Known coordinates further restrict latent pairs. Inconsistent inputs raise ValueError.
* `active` and `fresh` describe binary indicators of any active hour and any fresh prompt, respectively, within the query. `counts` (single-stream API only) describes the total fresh-prompt count. Each returns lower and upper bounds for A, B and A minus B, in that order. `outcomes` lists every jointly attainable tuple (active A, active B, fresh A, fresh B).
* A bound is exact for its objective under this observation model. The same completion must account for both rules in a paired difference. Different objectives can attain extrema on different completions. Summing separate event bounds can produce conservative aggregate bounds when histories overlap. A raw input gap does not by itself establish a missing score. The caller defines score availability and the clinical evaluation interval.

## Why the algorithm is exact

At hour t a rule with reset R is active if any of the R cells ending at t is 1. It issues a fresh prompt only when cell t is 1 and the R cells **strictly before** t are all zero. After R observed zero cells the rule is off. The number of consecutive preceding zeroes, capped at R, determines the next transition. A crossing resets that number to zero. A noncrossing increments it up to the cap.

For a common stream, one run length capped at the larger R suffices for both rules. For nested streams the state contains both capped run lengths. Unknown prehistory supplies only reachable states under the threshold ordering. Earlier history beyond the largest R cannot affect either state. At each query cell the algorithm follows **every** compatible transition, retaining a bit set of all jointly attainable four-flag outcomes at each state. The common-stream implementation also retains the extrema of the three additive count objectives at each state. Every retained value has a witnessing history. Any history ending in a given state has the same feasible future actions, and future flags combine by logical OR. Induction over query hours therefore preserves exactly the necessary information, including the paired count difference.

For query length T and reset cap M, the shared-state search costs O(T·(M+1)) time after input validation and prefix handling. Nested thresholds cost O(T·(A+1)·(B+1)) time, with at most three successors per state, after validating and initialising the preceding M cells. Only current and next state tables are needed. No long missing sequence is enumerated.

At a common threshold a shorter reset always produces a superset of fresh prompts and a subset of active hours. This is a mathematical ordering of the rules. A changed ranking by itself establishes no clinical benefit. With separate thresholds, latent score values must still respect nesting. Exactness assumes all permitted choices across time are feasible. Additional score constraints such as overlapping smoothing windows, restricted score ranges, censoring, clock uncertainty or escalation rules can invalidate that model or widen these bounds relative to a richer one.

## Verification

Run `python3 -B test_uncertainty.py` inside this folder. The independent reference directly slices completed histories and enumerates bounded latent cells in synthetic inputs. Five test groups passed, including 93,128 shared and 118,432 nested exhaustive comparisons, 63 further 96-hour nested comparisons at resets 8 and 24 with six unknown cells, explicit boundary and input-validation cases, and all-unknown checks. No patient data are used.
