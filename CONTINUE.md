[REBOUND](README.md) / [Investigation](research/README.md) / Continue the work

# Where someone else could take over

If you maintain a neonatal recording archive, there is one question we would especially like you to try. **Can you settle a disputed count more cheaply than reopening the whole recording?**

You can test this without giving us access to a single recording. Please keep clinical files, timestamps, requests and replies inside your approved environment.

## First choice · A paired archive and export

We could recover the original count on controlled copies. We could not measure staff effort, determine what a real secondary source retains or test an independent implementation in a working laboratory. An archive engineer and a research analyst with access to both versions could do that.

1. Choose a consecutive series of exports before inspecting outcomes. Define the unit, threshold, duration, recovery, recording edges, treatment of invalid samples and comparison windows in advance. Record which files cannot be aligned.
2. Keep the source concealed. Run the existing workflow, a simple regional check and [REBOUND](USAGE.md) on each export. Save the initial answers, disagreements, refusals and request sizes. Include days with no events.
3. Have the archive operator answer only the requested bins. Keep unavailable bins unknown. Record staff minutes, read operations, elapsed time and whether the source actually permitted selective access.
4. Independently count the full source on the identical grid. Verify that the export agrees on every shared known classification. If averaging, masking or clocks changed, record a mapping failure separately. A more complete source can still contain artifacts.
5. Compare the same windows across methods. Report coverage of the source count, wrong confident calls, unresolved cases, correct directions, intervals retrieved and total effort. Preserve the denominator of rejected recordings and group repeated windows by infant.

**What would change our view?** A compatible source outside the exact interval is a reason to stop and investigate the implementation or mapping. If full exports are cheaper or the local method already resolves the same decisions, use that method. Where no second copy exists, uncertainty reporting is the only remaining benefit. A lab choosing to use the tool again on its own work would mean more to us than another internal benchmark.

## Second choice · When should a warning repeat?

**For a neonatal team and human-factors researcher.** We separated time under a warning from new requests for attention. Personalisation reduced repeats but lost some early opportunities. A culture timestamp could not tell us which reminder would have helped.

Start by defining a useful review with the people receiving messages. A suitable study would need time-stamped clinical concern, reviews, interventions and actual staffing context, including situations in which a review was already underway. First replay rules silently under local governance. Measure first opportunities, repeats, display time, actionability and concentration by infant. An unlinked message is not a false alarm by definition.

Reuse the [replay specification](research/alerts.md) and the [shared-history calculation](research/uncertainty/README.md). The latter accepts threshold decisions, not waveforms. We would leave the search for new reminder intervals closed until the value of another review can be measured.

### When the inputs themselves are uncertain

**For an evaluation engineer.** Our deliberate removal tests could erase an apparent lead without changing the total messages. They depended on a restricted menu of losses, and the two leads were already inconclusive. We would keep this as a check inside an existing evaluation.

If a future decision genuinely depends on an apparent advantage, first estimate paired uncertainty by infant. Then map missing input intervals to every score that uses them. Recompute affected scores in both rules from the same masked inputs. Compare preserving overall message totals with preserving each infant's totals and downstream timing. Use real quality logs to decide which loss patterns deserve attention. The [hourly module](research/uncertainty/README.md) bounds unknown crossings only. It cannot stand in for recomputing a score that is present but changed.

## Conditional · Physiology questions

| Question | What we could establish | What would justify reopening it |
| --- | --- | --- |
| Does the interval between heart-rate and oxygen recovery carry infection-specific information? | [Lag decomposes into onset and duration differences](research/README.md). Adding it to dip summaries gave little incremental reach. The available channels cannot identify the mechanism. | A physiology group with synchronised respiratory signals, quality markers, averaging settings and intervention times could compare genuine pairs with mismatched pairs matched on depth, age and support. Test each lag component against simple burden measures first. |
| Can the first seconds of an oxygen drop predict persistence? | The [frozen-prefix design](research/oxygen.md) found useful historical information but very little added transfer gain over personal oxygen history. Episode totals concealed unequal reach. | A monitoring group with an independent population, known treatment timing and a defined research decision could reuse the 15- and 20-second comparisons. Separate predictions under historical care from causal claims. Preserve the same eligible group when comparing inputs and report infant-level reach. |

We would not resume either direction solely because more computing power became available. Better measurement and a decision someone can act on are the scarce resources.

## What is available here

The [oxygen auditor](USAGE.md), [short independent implementation](check_ranges.py), mathematical tests and [hourly research module](research/uncertainty/README.md) run without clinical data. The historical virtual NICU, fitted models and raw recording pipelines are outside this distribution. The published aggregates describe past work. Recreating those studies requires independent permission, source access and a new implementation or separately reviewed transfer.

Please share only code, mathematical examples or findings cleared for public release. Do not put patient information into a GitHub issue. No hospital use, independent adoption or benefit to families has been established.

[Back to REBOUND](README.md)
