[REBOUND](../README.md) / [Investigation](README.md) / 3 &nbsp; · &nbsp; [Next — Continue the work →](../CONTINUE.md)

# Which readings matter?

A missing second can break a long run into two short ones. It can also separate two long runs that would otherwise merge. When we treated every gap the same way, those effects could cancel.

Daily counts of prolonged oxygen drops are an existing research task. The [TarOx study](https://bmjpaedsopen.bmj.com/content/8/1/e002583) and [AreOS registry](https://clinicaltrials.gov/study/NCT04223258) illustrate why the distinction between “at least a minute” and “longer than a minute” matters. Our question was whether an incomplete export determined the answer under a specified rule.

## What can be proved

For the main audit we counted every qualifying run inside a fixed window, clipping at both edges. A single non-low bin separated runs. There was no six-second clearance requirement from the prediction study.

1. A known break makes the two sides independent. Within a region, fill all gaps as breaks. If no run qualifies, zero is possible. If a known qualifying run survives, filling every gap low can merge all the lows into one. That gives the minimum.
2. For the maximum, finish a qualifying run as early as possible and take the first available break. No later separation can leave more room for the next run. The [proof](../PROOF.md) covers longer recovery rules and the version that counts only runs touching a measured low.
3. For uninterrupted runs, keep a missing bin in the request exactly when two allowed completions differing only there can have different counts. Omitting that bin could give identical replies for different answers. Conversely, change omitted bins one at a time. None can alter the count. This proves [minimality of a fixed request](../ESSENTIAL.md).

The guarantee is about the number of bins requested before seeing replies. An adaptive request might stop earlier. The cheapest archive operation might be one full export. A fixed count does not determine episode boundaries, duration, cause or clinical importance.

## Could a shorter program do this?

**Yes, for the strict range alone.** The [challenge script](../check_ranges.py) contains a short implementation on an expanded grid. It splits at known breaks and searches for the earliest available separator after each qualifying span. It agreed with the compressed implementation on 83,652 small input and duration pairs checked against 757,304 literal completions, and on 800 day-length mathematical checks. The latter used constructed patterns. This was an independent implementation check within the project, not external replication.

Try it from the repository root with a build you trust.

```sh
python3 build.py
python3 -I -B check_ranges.py dist/rebound.pyz
```

The strongest example uses four-second bins. Write **L** for low and **?** for unknown. In one region, take 15 low bins, a gap of one bin, seven low bins, another one-bin gap and seven low bins. The first 15 bins already count. If both gaps break the run, the two short pieces fail. If both are low, everything merges. Either way we count one. A break followed by a low gives two.

Repeat that region twice, separated by a known break, and pad to a day with non-lows. The day is 99.9815% observed. Its count can be two to four. A second day with three definite events could be higher, equal or lower. Even treating each region separately fails if the two gaps within it must always get the same answer.

Use the small reference if a strict range is all you need. The full tool also handles compressed runs, longer recovery, proof examples, targeted requests and checked replies. Existing [threshold detectors](https://github.com/UVA-CAMA/NICUHDF5Viewer/blob/9bacd9abb6003bc2eded794e7ef2cf252738541c/threshcross2.m) already count events. We examined source and exercised selected [pobm](https://pypi.org/project/pobm/1.2.0/) functions on an abstract example. A single answer under one policy is a different task. We make no claim of worldwide priority.

## What the historical recordings permitted

**Observed ambiguity, unknown truth.** Only 17,757 of 101,936 complete 24-hour age windows had at least 99% nominal oxygen coverage. They came from 1,189 infants. We used the one-second support grid, with saturation strictly below 80% for at least 60 seconds. The audit allowed each unknown second either status independently. Some completions may be physiologically implausible.

| Question | Result |
| --- | ---: |
| Days with an invariant count | 6,234 |
| Days where treating all gaps as breaks or all as low gave the same count | 6,780 |
| Of those agreements, days still admitting another count | 546 |
| Still ambiguous when each counted event had to touch a measured low | 499 |

Among 9,331 adjacent-day pairs, those two uniform policies agreed on a strict direction 4,898 times. Of these, 1,146 allowed a strict reversal. Requiring measured low support cut that to 165. Also giving each entire gap just one status cut it to 142. Pairs may share days and infants.

**A harder comparison.** Apply both restrictions to both methods. Let the simpler method choose a uniform fill independently in each region between measured breaks. Of 4,907 pairs it called strictly ordered, only 24 across 18 infants could still reverse. The denominator changes because the comparator changed. When we excluded days with any gap over ten seconds, only 43 pairs remained. None of the 28 agreed directions could reverse. These are possibilities, not measured errors.

## What happened when we knew the answer?

We hid readings only on copies. Each experiment below asks a different question.

- **One random hole.** In 41,451 complete ten-minute windows containing a low, removing four adjacent seconds made the break rule wrong 783 times and the all-low rule wrong three times. They never agreed on a wrong count. The interval covered every original and withheld 805 point answers.
- **Deliberately adverse losses.** In 356 infants we could select two nonoverlapping snippets, hiding part of a long run in one and a short separation in the other. Both shortcuts counted two instead of three in total. We selected these examples for that property. They cannot estimate its frequency.
- **A second export.** In a follow-up test, we used all 6,234 days whose original count was fixed. We overlaid only the gap pattern of a randomly selected qualifying day from a different infant at the same development unit, preserving existing holes. One draw per recipient day, with replacement, seed 378003. After masking, 4,614 days fell below 99% coverage.

In the export test the uniform fills agreed on 3,672 days and were wrong on six. The stronger per-region range missed the original on three days, but never agreed on a single wrong count. REBOUND covered all originals, certifying 3,636 immediately and leaving 2,598 open.

### Where the simpler check did better

Of 1,471 adjacent masked pairs, 577 had different original counts. A strict call means a method claimed one day was higher. A wrong call includes a true tie.

| Method | Strict calls | Correct | Wrong |
| --- | ---: | ---: | ---: |
| Accept the direction when both global fills agree | 501 | 496 | 5 |
| Choose a uniform fill separately by region | 424 | 424 | 0 |
| Require the entire exact range to agree | 391 | 391 | 0 |

The simpler method got 33 more answers right. Our guarantee required withholding them because another answer was still possible. We found no observed directional error advantage over that stronger alternative in this test.

### What the request bought

| Retrieval plan on those 6,234 copies | Intervals | Seconds |
| --- | ---: | ---: |
| Ask for gaps in every region long enough for an event | 9,232 | 578,161 |
| Ask for the minimum fixed set | 7,389 | 569,439 |

The difference was about 20% of separate intervals but only 1.5% of seconds. The source copies supplied 567,244 of the requested seconds. Even with 2,195 unavailable, all 6,234 counts became fixed again. Selecting days with a known original count and having the originals available made this a software test. It does not establish that a hospital can retrieve the same information or that doing so saves time.

## What was verified

The extended tests checked 147,615 small input and setting combinations against 1,310,715 complete classifications, including 738,075 witnesses to attainable counts. For the [fixed request](../ESSENTIAL.md), we checked 7,359,450 single-position flips. These checks test the discrete mathematics. They cannot validate a clinical endpoint. The [verification commands](../USAGE.md#inspect-and-verify) need no patient data.

The [next test](../CONTINUE.md) needs an archive operator with a real export problem.

[← Oxygen persistence](oxygen.md) · [Run the tool](../USAGE.md) · [Continue the work →](../CONTINUE.md)
