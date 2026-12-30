# REBOUND

**Which missing oxygen readings could change an episode count?**

REBOUND is an offline Python tool for checking counts of prolonged drops in recorded oxygen saturation. It reports the lowest and highest possible counts, compares two separate windows and can generate a list of missing intervals to check against an archive.

**REBOUND is research software, not a clinical decision-making tool.** Keep recordings and outputs local. Never use this software to change patient care, alarms or oxygen delivery.

## Try it in a minute

Use Python 3.10 or newer. No packages, accounts or clinical data are required. Download [rebound.pyz](https://github.com/TheCrazyDept/rebound/releases/download/v0.1.0/rebound.pyz) and [its checksum](https://github.com/TheCrazyDept/rebound/releases/download/v0.1.0/rebound.pyz.sha256) into the same directory. On macOS, verify the file and run the offline demo.

```sh
shasum -a 256 -c rebound.pyz.sha256
python3 -I -S rebound.pyz demo
```

For the examples and tests, [download the source](https://github.com/TheCrazyDept/rebound/archive/refs/tags/v0.1.0.zip), extract it and run the commands from the repository root.

```sh
python3 rebound.py demo
```

The example has **17 missing seconds**. Only two can change the count. Suppose a drop must last at least 60 uninterrupted seconds to count.

| Part of the example | If the missing second was low | If it was at or above the cutoff |
|---|---|---|
| 60 seconds low, one missing, 60 low | 1 long drop | 2 long drops |
| 30 seconds low, one missing, 30 low | 1 long drop | 0 long drops |

Both uniform guesses give two drops. Different answers at the two gaps give **one or three**. The remaining 15 missing seconds sit between known breaks and cannot form a minute-long drop.

## Check the count, then check a reply

```sh
python3 rebound.py audit examples/example.csv --step 1 --request query.csv
python3 rebound.py compare examples/example.csv examples/reference.csv --step 1 --disjoint
python3 rebound.py audit examples/example.csv --step 1 --answers examples/answer.csv
```

The first command writes a new request for the seconds starting at 61 and 153. The second compares the uncertain count with a separate window containing two drops. The difference can range from −1 to +1. The last command checks the supplied example reply and fixes the count at **3**, leaving 15 seconds missing. The examples contain only abstract test patterns.

## Use your own recording

Prepare a local CSV with the header `second,spo2`, elapsed whole seconds and oxygen saturation in percent. Keep gaps on the clock. For a recording with one-second bins, run `python3 rebound.py audit export.csv --step 1`. Choose the actual bin width and review the [input rules](USAGE.md) before interpreting results. With the standalone download, substitute `rebound.pyz` for `rebound.py`.

## When to use it

- **An export has gaps.** Determine whether any allowed values in the gaps could change the count.
- **You need to compare two windows.** Check whether the direction of the difference is certain. Both windows must be equal in length, disjoint and measured the same way.
- **A more complete source exists.** Request the smallest fixed set of missing bins that determines the count under the strict rule. If exporting the entire window is cheaper, do that instead.

Every unknown bin can independently fall below the cutoff or meet or exceed it. The limits describe what that model permits. Some possibilities may be physiologically unlikely. Nothing is imputed. No algorithm can retrieve a reading the archive never captured.

The lower and upper counts are both attainable within the supplied window under the stated rules. A fixed count does not establish the timing, identity or duration of individual episodes.

The minimum request applies when one non-low bin ends an episode. It minimises bins selected before seeing any answers. It does not guarantee the fewest archive operations, shortest staff time, or exact event locations. The tool checks a reply against the file and settings. The operator must verify the source and timing.

## Documentation

| Start here | Contents |
|---|---|
| [Input and command guide](USAGE.md) | CSV, clock alignment, duplicates, edge cases, Python interface and replies |
| [Count bounds](PROOF.md) | Why the minimum and maximum are attainable |
| [Minimum fixed request](ESSENTIAL.md) | Which missing positions can change a count |
| [Short examples](INFLUENCE.md) | How a particular answer can establish a result |

## Build and verify

```sh
python3 -B -m unittest discover -v
python3 build.py
python3 -I -S dist/rebound.pyz demo
python3 -I -B check_ranges.py dist/rebound.pyz
```

The last command compares the strict counting logic with a short, expanded-grid implementation and checks small inputs by enumerating every completion. For extended tests on macOS or Linux, run `REBOUND_EXHAUSTIVE=1 python3 -B -m unittest discover -v`.

## Scope and provenance

Version 0.1.0 runs locally. The archive checks were developed using the [PreMo v1.0 dataset](https://doi.org/10.18130/V3/KCBTMS), Ian German Mesner, 2026, University of Virginia Dataverse. The research archive and patient-level outputs are excluded. The included tests require no clinical records. Please keep patient data out of issues, pull requests and logs.

The software checks a counting rule. Clinical benefit, adoption by independent teams and operational time savings have not been established.

Created by **Eiffel Loh** with AI assistance at [The Crazy Department](https://github.com/TheCrazyDept).

## Reuse

Eligible original software, tests and example files are available under the [MIT licence](LICENSE). Eligible original explanatory materials are available under [CC BY 4.0](LICENSE-DOCS.md). These grants exclude third-party materials and the PreMo dataset.
