[REBOUND](../README.md) / Investigation &nbsp; · &nbsp; [Next — Warning policies →](alerts.md)

# What could we have known at the time?

A baby’s heart rate and oxygen saturation both fall. The heart rate comes back first. Could a change in the way those signals recover give a clinical team earlier warning of infection?

That was the reason for the name REBOUND. There was a problem with our first idea even before we opened a recording.

## A longer recovery gap has several explanations

Call the difference between the two recovery times the oxygen recovery lag. For one paired disturbance with consistent start and end definitions,

```text
oxygen end − heart-rate end
    = (oxygen start − heart-rate start)
    + oxygen duration − heart-rate duration
```

The lag can grow when the heart rate recovers **faster**, even if oxygen recovery stays the same. A later oxygen onset also widens it. [Earlier observations of breathing pauses](https://pubmed.ncbi.nlm.nih.gov/3963865/) and [work on monitor averaging](https://pubmed.ncbi.nlm.nih.gov/22960097/) gave us reasons to be cautious. Two channels alone could not tell us when breathing resumed, whether staff intervened or why an infant's pattern changed.

We kept lag as a candidate input. We gave up the idea that a large lag on its own identified infection. Nor could a low score tell us it was safe to withhold treatment.

## The question we could put to a recording

Imagine a warning starts 30 hours before a blood draw. It remains visible throughout the last day. Someone checking a display might see it. Someone waiting for a new message might hear nothing. Did the system reach the infant in that last day?

That depends on what the system is meant to do. The [Pulse Oximetry Warning System study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10314957/) distinguished prediction over 24 hours from assessment of alarm activity over 72 hours. [Neonatal alarm simulations](https://pubmed.ncbi.nlm.nih.gov/39047574/) and [circEWS](https://github.com/ratschlab/circEWS) already addressed notification policies. We chose to compare the messages and the continuing display separately, including what happens when observations disappear. Our scores were research comparators. We did not reproduce a clinical system.

## Building the virtual NICU

The virtual NICU was a historical replay engine. It could change a decision rule while holding the recording fixed. It had no model of how a clinician, parent or infant would respond. Every replay inherits the care that actually occurred.

1. **Check the source.** We reconciled the 3,853 files of PreMo v1.0 against the versioned inventory and provider digests. We checked sample order, timestamps, repeated rows, units, missing values and clinical joins. We processed one recording at a time. An earlier compact representation was checked against the original records, including order and missingness.
2. **Keep time on the clock.** We aligned observations to age since birth. We limited the support of a reading to its nominal spacing and clipped it at the next timestamp and recording boundaries. Conflicting readings could leave a channel unknown. We required usable measurements together for paired summaries. We could not align infants to an actual nursing shift.
3. **Choose the clinical reference before checking coverage.** We used the first qualifying positive culture labelled septicemia after 72 hours of age, with at least five days of intravenous antibiotics recorded and no flagged contradiction. We never substituted a better-recorded later draw. The treatment criterion may exclude severe cases. Collection time cannot date infection onset or the first clinical concern.
4. **Separate development from evaluation.** The source spans four US units. We chose two for development with contrasting sampling clocks and usable event histories. Two remained reserved. No predictive results here come from those reserves. The initial study of coverage used a stricter continuity screen than the later replay.

### What survived the recording checks?

| Development population or exposure | Count |
| --- | ---: |
| Infants with clinical records | 3,730 |
| Nonempty physiological recordings | 1,717 |
| Original rows in those recordings | 5,815,592,671 |
| Hours of usable paired signals at eligible ages, rounded | 2,026,212 |
| Infants with at least one hourly score | 1,635 |
| Hourly decisions with a score | 2,062,436 |
| First qualifying draws | 264 |
| With a recording | 144 |
| With a score in the preceding day | 116 |
| With every preceding 48-hour score | 93 |

A scored hour could use incomplete inputs, so scored hours can exceed paired hours. The initial coverage screen asked for at least 90% paired time, no gap over two minutes and at least five minutes of coverage in each ten-minute block. A good daily percentage alone could hide a gap exactly where a rule needed evidence that a warning had cleared.

The replay used completed ten-minute blocks. Each needed five minutes of paired readings. At each whole hour we required 18 of the previous 24 blocks and four of the most recent six. We used the preceding four hours of data. Future diagnoses, treatments and remaining length of stay could not enter a decision. We checked decisions on truncated histories.

Of the 264 first draws, 120 had no nonempty recording and another 28 had no score that day. **Those 148 were unevaluable.** A gap in an archive tells us little about what staff could see. Counting these infants as misses or quietly dropping them from the story would both mislead.

## Reading the evidence

| Chapter | What another team can inspect |
| --- | --- |
| [1 · Warning policies](alerts.md) | Why the apparent winner changed with the definition of a warning. The personalised challenger, reminder timing and deliberate loss tests. |
| [2 · Oxygen persistence](oxygen.md) | How a model can find more episodes and reach fewer babies. How we separated past and future. |
| [3 · Counting with gaps](audit.md) | The proof, simpler alternative, tests with known answers and cases where the simpler method did better. |
| [Where to take over](../CONTINUE.md) | What to repeat, what would change our decision and what we would leave closed. |

## Sources and limits

Data credit goes to Ian German Mesner, 2026, [PreMo v1.0, University of Virginia Dataverse](https://doi.org/10.18130/V3/KCBTMS). The [dataset description](https://doi.org/10.64898/2026.04.15.26350178) gives the recording context. The data have their own ODC-By 1.0 and confidentiality terms. This repository contains no clinical records, fitted models, patient examples or hospital mappings.

These are aggregate findings from one development programme. We used whole infants for training splits. Repeated episodes, adjacent days, new hypotheses on the same recordings and different implementations by the same team do not provide independent clinical validation. Earlier published work may overlap the source population.

The public software and abstract examples can be run independently. The full replay depended on the source archive, cohort decisions and private pipelines. We removed local bulk recordings and reproducible caches at closeout. We retained the methods, code, audit trail and results privately. The chapters give a reconstruction guide, not a promise of one-command replication.

[Next — What counts as a warning? →](alerts.md)
