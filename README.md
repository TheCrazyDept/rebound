# REBOUND

**Project 004 · Eiffel Loh · [The Crazy Department](https://github.com/TheCrazyDept)**

[Read the investigation](research/README.md) · [Run the software](USAGE.md) · [Continue the work](CONTINUE.md)

I started REBOUND as an undergraduate with a laptop, access to AI and a question I cared about. Could we give someone looking after a premature infant a reason to check on that baby sooner?

I wanted to be able to tell a family we had helped. I can't say that. We never established that our work improved care for a single infant.

What I am proud of is how far we took the question, including the times we had to give up an idea we liked. One comparison came down to a difference of five babies. I can explain the tool we eventually built with an example involving just two missing seconds.

— Eiffel Loh

## What happened in our virtual NICU

We built a laboratory that could replay historical recordings one hour at a time. A proposed warning rule could see only what had been recorded up to that point. We could rewind the same history, change the rule and count who would have received a new prompt. No messages went to clinical staff.

Across **1,717 recordings from two neonatal intensive care units**, the development pipeline processed **5,815,592,671 source rows**. The number that most constrained us was **116**. That was how many infants with a qualifying blood culture had a score we could evaluate in the preceding day.

| Question | What changed our minds |
| --- | --- |
| [Would a fresh warning reach more infants sooner?](research/alerts.md) | Our selected strategy reached 29 of those 116 infants six to 24 hours before collection. A simple reminder reached 34. |
| [Could we tell which oxygen drops would last?](research/oxygen.md) | A richer model found 13,781 more prolonged drops than a model using the early oxygen trace. It found at least one in 160 fewer infants. |
| [Could we trust the count itself?](research/audit.md) | Two ways of handling gaps sometimes agreed on the wrong answer. We could work out exactly which missing readings could change it. |

The last question became the software you can use here. The [research record](research/README.md) explains the earlier ideas, the comparisons we lost and the parts another group can test.

## What REBOUND does today

REBOUND audits counts of prolonged drops in recorded oxygen saturation. Give it a recording on a regular time grid. It returns the lowest and highest possible counts, flags uncertain regions and can compare two disjoint windows. For uninterrupted runs it can also tell you the smallest fixed set of missing bins to check in a more complete archive.

**This is research software, not a clinical decision-making tool.** Never use it to change care, alarms or oxygen delivery. Keep patient records and outputs local.

### Try it in a minute

Use Python 3.10 or newer. No packages, accounts or clinical data are required. From a copy of the repository, run

```sh
python3 rebound.py demo
```

Or download [rebound.pyz](https://github.com/TheCrazyDept/rebound/releases/download/v0.1.0/rebound.pyz) and [its checksum](https://github.com/TheCrazyDept/rebound/releases/download/v0.1.0/rebound.pyz.sha256). On macOS, in the download directory, run

```sh
shasum -a 256 -c rebound.pyz.sha256
python3 -I -S rebound.pyz demo
```

### Two missing seconds

This is an invented logic example. Count uninterrupted low runs lasting at least a minute. A known break separates the two rows.

| Recorded pattern | Missing second breaks the run | Missing second is low |
| --- | ---: | ---: |
| 60 seconds low · **?** · 60 seconds low | 2 | 1 |
| 30 seconds low · **?** · 30 seconds low | 0 | 1 |
| Total if both gaps get the same answer | **2** | **2** |

The first gap can merge two long runs. The second can turn two short runs into one long one. The effects cancel if we give both gaps the same answer. Let the answers differ and the count can be **one or three**.

The example has another 15 seconds missing between two known breaks. Even if all 15 were low, that stretch could never reach a minute. Those seconds can stay missing. [Try the supplied reply](USAGE.md) to see the count settle at three.

The limits are attainable under the chosen rules. They describe what the recording permits. They do not give probabilities or recover a baby's physiology.

## Where to go next

- **Use the tool** — [Prepare a CSV, check a reply and compare windows](USAGE.md) or [download v0.1.0](https://github.com/TheCrazyDept/rebound/releases/tag/v0.1.0).
- **Check the reasoning** — [Count bounds](PROOF.md), [minimum fixed request](ESSENTIAL.md), [short explanations](INFLUENCE.md) and [the independent counting challenge](research/audit.md#could-a-shorter-program-do-this).
- **Build on the work** — [A reusable module for missing warning histories](research/uncertainty/README.md) and [questions worth taking over](CONTINUE.md). The alert module is separate from the released oxygen tool.

## Credit and reuse

Eiffel Loh directed Project 004 and made its release decisions. AI assistance included programming, mathematical reasoning, verification and writing. The project used [PreMo v1.0](https://doi.org/10.18130/V3/KCBTMS), Ian German Mesner, 2026, University of Virginia Dataverse. See [sources and evidence limits](research/README.md#sources-and-limits). Please keep patient information out of issues, pull requests and logs.

Eligible original [software is MIT licensed](LICENSE). Eligible original [explanatory materials are CC BY 4.0](LICENSE-DOCS.md). External datasets and third-party materials are excluded.
