[REBOUND](../README.md) / [Investigation](README.md) / 2 &nbsp; · &nbsp; [Next — The count audit →](audit.md)

# Will this drop last a minute?

A blood draw was a difficult clock to defend. We could see a drop in recorded oxygen saturation, pause it and check what the instrument recorded next. Could the infant's recent history and heart rate tell us more than the early oxygen trace alone?

[Previous work](https://doi.org/10.1001/jama.2015.8841) associated prolonged episodes with later outcomes in a particular cohort. [Predicting duration](https://patents.google.com/patent/US11877868B2/en) also has prior art. We treated one minute as a research endpoint. Neither a treatment threshold nor a universal biological boundary follows from this choice.

## Freeze the input, then reveal the future

- Start at the first recorded saturation below 80% following six documented seconds at or above 80%. Recrossings without that clearance do not create fresh eligible starts.
- Keep only drops continuously below 80% through the observation at +15 seconds. The two development clocks gave readings at most two seconds or one second of nominal support respectively. Clip at the next timestamp. Device averaging is a separate process.
- Freeze the inputs at the landmark. A prolonged run stays low through the first 60 seconds, covering offsets 0 through 59. Any recorded non-low in that span proves the uninterrupted run was shorter. If the rest is incomplete and no break is known, return unknown.
- In four pilot recordings, truncating and changing later observations left 3,244 prefixes at +15 and 2,455 at +20 unchanged. A second implementation matched all 22,796 tree score checks after grid construction. This did not test a live monitor.

We found **1,363,589 eligible drops in 1,601 infants**. Of these, 282,672 persisted, 1,027,093 were shorter and 53,824 remained unknown. Paired heart rate at the landmark was missing in 26,018. The tenth of recordings with the most prolonged drops accounted for about 68% of them.

## A better episode count hid a loss of reach

**Unsuccessful prediction study.** We kept infants together in five folds and also trained at one unit and tested at the other in both directions. We used fixed 40-round boosted trees of depth at most three, up to 70,000 training events per fit and 60 fits including sensitivity checks. The grouped comparison gave each method the same 136,358 flags, roughly the top tenth per evaluation group and unit. Unknown endings consumed capacity. This retrospective ranking uses the test score distribution and cannot run as a live alarm threshold.

| Information available | Prolonged found | Prolonged missed | Shorter flagged | Unknown flagged | Infants with a prolonged hit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Oxygen level and slopes | 46,225 | 236,447 | 82,366 | 7,767 | 1,082 |
| Early oxygen trajectory | 55,178 | 227,494 | 72,168 | 9,012 | 1,072 |
| Add heart rate | 58,548 | 224,124 | 68,360 | 9,450 | 1,078 |
| Also add recent clusters | 67,497 | 215,175 | 61,704 | 7,157 | 954 |
| Also add recovery history, full model | 68,959 | 213,713 | 61,863 | 5,536 | 912 |
| Oxygen and personal oxygen history alone | 67,496 | 215,176 | 63,290 | 5,572 | 870 |

The full model found 13,781 more prolonged drops than the early oxygen trajectory. That was 4.88 percentage points of confirmed prolonged episodes, below our five-point engineering target. The 95% interval was 3.23 to 6.64 points across 5,000 whole-infant resamples at fixed ranks.

Of the 1,390 infants with a confirmed prolonged drop, both methods found at least one in 884. The full model gained 28 infants and lost 188. Giving each infant equal weight reduced mean recall by 3.63 percentage points. Repeated hits in a few histories can dominate the episode score.

**The comparator matters.** Against oxygen with personal history, the full model reached 42 more infants in grouped testing. But across the two direct transfers it gained only 147 events in total, gaining 278 in one direction and losing 131 in the other. The incremental transfer gain was 0.05 points, interval −0.34 to +0.42. We could not make a strong case for the added complexity.

## Could five more seconds explain the gain?

At +20 seconds, oxygen trajectory alone identified 68,080 prolonged drops at the same total flag budget. By then 349,860 drops had ended and another 27,147 could no longer be confirmed eligible. Among the same 986,582 survivors, a separate transfer check ranked one tenth at each landmark. Oxygen alone found 41,047 at +15 and 48,506 at +20. The full model found 51,816 and 57,039.

The remaining 45 or 40 seconds to a minute are a property of the research clock. We cannot infer a safe delay, spontaneous recovery or an appropriate time to intervene.

## What survived the checks?

Using the frozen scores, the full model's gain over early oxygen trajectory was 3.54 points for 45 seconds and 7.13 for 90 seconds. Requiring ten consecutive non-low seconds for recovery gave 2.30 points. Thinning one-second recordings to alternate two-second phases changed eligibility while leaving a positive gain on that subset. Thinning cannot reproduce different device averaging. A conservative rule that censored any gap before a minute raised unknown endings to 145,976.

The predictor stayed in the laboratory. We still needed a way to tell which conclusions depended on how a gap was treated. That problem could be tested against known answers.

[← Warning policies](alerts.md) · [Next — Which readings matter? →](audit.md)
