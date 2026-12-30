[REBOUND](../README.md) / [Investigation](README.md) / 1 &nbsp; · &nbsp; [Next — Oxygen persistence →](oxygen.md)

# What counts as a warning?

**Demonstrated in historical replay.** Two rules issued nearly the same number of messages. Depending on whether we counted a continuing warning or a fresh prompt, we would have chosen opposite rules.

## Replaying an hour

Our physiology index summarised the distributions of heart rate and oxygen saturation and their simultaneous correlation over four hours. Each hour the score could be high, below threshold or unavailable. Each infant stayed in one of five evaluation groups. Scores and thresholds came from other infants.

A reset rule can start a fresh warning at a high score after a specified number of consecutive observed low scores. A gap cannot certify a low. A warning is definitely active when we see a high in the window ending now. A timer instead allows a high to prompt again after an elapsed interval since the last message. It has no continuing display.

Take an invented history with two high scores, 30 and 14 hours before collection, and 15 observed low hours between. Both resets show a warning in the final day. The eight-hour rule can start again at −14 hours. The 24-hour rule is still active.

At a common threshold the shorter reset can only add starts and shorten active periods. To move beyond that mathematical fact we calibrated thresholds separately, initially pooling the development units. The target of five prompts per 100 scored infant-days was an engineering comparison. A scored day means 24 available decisions. We have no evidence that this workload is acceptable.

| Pooled physiology comparison | 8-hour reset | 24-hour reset |
| --- | ---: | ---: |
| New prompts per 100 scored days | 5.07 | 5.00 |
| New prompts across all stays | 4,355 | 4,296 |
| Share of scored time definitely active | 3.9% | 19.9% |
| Infants with an active warning in the final day, of 116 | 42 | 89 |
| Infants with a new prompt in that day, of 116 | 29 | 20 |
| Infants with a new prompt 6–24 hours before the draw, of 116 | 21 | 10 |

The shorter rule gained 27 infants and lost 18 on the daily measure. Its net gain of 7.8 percentage points had a paired 95% bootstrap interval of −3.45 to +18.97 points with fitted decisions held fixed. A lead in the table was too little evidence to choose a winner.

**A budget can be met two ways.** For the 24-hour reset, a high threshold produced 4.999 prompts per 100 scored days and a lower threshold produced 5.011. The display was active for 19.9% versus 89.7% of scored time. A system that rarely turns off rarely needs to restart. Compare active time, repeats and who bears the interruptions alongside the overall count.

## Which inputs earned their place?

**Exploratory comparison.** We kept a 24-hour timer and changed the score. Thresholds were still pooled. Each column counts infants out of the same 116.

| Inputs | New prompt in last day | Prompt 6–24 hours before draw |
| --- | ---: | ---: |
| Age and recording quality | 17 | 15 |
| Burden of low readings | 36 | 19 |
| Physiology index | 34 | 22 |
| Physiology plus dips | 41 | 29 |
| Also include recovery timing | 42 | 28 |

Adding dips gained 13 daily cases and lost six relative to physiology alone. The conditional interval for the change spanned −1.7 to +12.9 percentage points. Adding recovery lag then gained one daily case and lost ground on earlier prompts. Our original idea had not earned a diagnostic interpretation.

## Could a more personal rule win?

**Unsuccessful primary comparison.** Here we calibrated thresholds locally using other babies at each development unit. That is why the reference counts below differ from the pooled table. We compared against the dip score with a 24-hour timer. We required at least five percentage points more early and daily reach, positive lower interval limits and safeguards on local performance, concentration, repeats and total messages.

We screened 68 strategies inside the training groups, including changes from an infant's own history, escalation, sustained elevation, rises since a prompt and declining thresholds for repeats. We also examined 36 fixed comparisons. The search involved 1,484 evaluations across 32 fitting runs. Four outer groups selected a modified score with a 24-hour timer. One selected a rise-sensitive 12–48 hour rule. The result measures the selection procedure.

| Locally calibrated rule | Early, of 116 | Day, of 116 | 72 hours, of 119 | Messages | Repeats within 24 h |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dip timer, 24 h | 34 | 46 | 53 | 4,336 | 891 |
| Selected strategy | 29 | 42 | 52 | 4,355 | 812 |
| Departure from personal baseline | 32 | 44 | 58 | 4,275 | 413 |
| Add recovery lag | 33 | 45 | 52 | 4,322 | 882 |
| Escalate by tier | 23 | 28 | 36 | 4,263 | 2,639 |
| Dip timer, 48 h | 21 | 31 | 62 | 4,316 | 0 |

Six infants gained an early opportunity and eleven lost one. The paired change was −4.3 percentage points, with a 95% interval of −11.2 to +2.6 from 10,000 whole-infant resamples. Daily reach fell by 3.4 points, interval −10.3 to +3.4. Those intervals hold the fitted decisions fixed. They omit retraining and the search across alternatives. An internal second implementation checked 193,104 messages across 46 strategies and 1,633 score prefixes. We corrected a reporting issue involving long gaps between messages. The figures here use the corrected counts.

The personalised baseline more than halved repeats, but we could not tell which reminders were unnecessary.

**Transfer failed the workload test.** When the selected procedure learned everything at one unit and moved to the other, rates were 15.33 in one direction and 1.57 in the other. Recalibration on separate local score histories brought them back near five. Early reach then tied the reference in one direction and lost in the other. Another set of weights was unlikely to resolve the missing clinical question of when to interrupt.

### Did the longer timer really buy earlier warning?

We crossed two thresholds with two timers. All rows use the same dip score.

| Threshold | Timer | Messages | Day | 72 hours |
| --- | ---: | ---: | ---: | ---: |
| Original | 24 h | 4,336 | 46 | 53 |
| Original | 48 h | 3,054 | 27 | 53 |
| Lower | 24 h | 6,383 | 50 | 62 |
| Lower | 48 h | 4,316 | 31 | 62 |

The nine additional infants over three days came from lowering the threshold. The longer silence paid for it in message counts. All 21 infants who lost a final-day prompt under the retuned 48-hour timer had an earlier message in the preceding two days. With the easier threshold, a reference crossing could be silent only if the longer timer had already prompted recently.

In 48 infants with six complete days of scores, the apparent advantage was five infants in the three days before collection and five in the earlier comparison period. We could not show that the shift was specific to impending collection. A message sent earlier may be valuable. We lacked the clinical clock needed to decide.

## Could the recording itself change the winner?

Two different problems arose.

**Unknown hourly crossings.** Keep observed scores fixed. Both rules must see the same missing history. After 24 low hours, one missing hour and then a high, there must be a prompt in the last two hours under a 24-hour reset. We cannot identify the hour. This explains how 20 individually timed cases could coexist with a lower bound of 21 cases with some prompt. In the pooled comparison, possible differences in fresh cases ranged from 0 to 15 and active cases from −53 to −41. The [preserved calculation and tests](uncertainty/README.md) run on abstract histories.

**Missing input to a score that still exists.** On copies of 93 complete 48-hour histories we removed one ten-minute block at a time. In the initial screen 28,255 of 28,331 positions left all scores available. In 99 of those tests at least one rule's prompt result changed. A flag for absent scores misses this failure. A separate raw-input check of the selected strategy changed its daily result in 87 of 1,392 repeated trials, including four with no missing score.

### The second invention we decided to keep small

We searched for the fewest lost intervals that could erase a lead. Each candidate hid time from both rules, preserved hourly availability and allowed at most one loss per eligible infant. We recomputed the affected scores, recorded each change in daily reach and whole-stay messages, then combined choices across infants while tracking both message totals separately. A tie needed zero net change in both totals. The final audit used a common admissible set of 28,247 positions per score.

| Constraint | Physiology, originally 29 vs 20 | Low-reading burden, originally 32 vs 28 |
| --- | ---: | ---: |
| Preserve each rule's total | 15 losses | 4 losses |
| Also preserve all messages from collection onward | 17 | 5 |
| Preserve each infant's totals instead | No tie in this search | 4 |

Fifteen losses produced a 26–26 tie. Protecting later messages put that tie beyond our original budget of 15. The second comparison could tie at 30–30. These minima apply only to the allowed edits. We chose them with hindsight and learned nothing about how often they occur naturally.

The check exposed a weakness missed by single deletions. Ordinary paired uncertainty had already given us reason to withhold both rules. A standalone product needed a task where the extra calculation could change what someone did. We turned to an endpoint visible in the oxygen recording itself.

[← The laboratory](README.md) · [Next — Will this drop last a minute? →](oxygen.md)
