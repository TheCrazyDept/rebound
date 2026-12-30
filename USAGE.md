# Running REBOUND locally

[REBOUND](README.md) · [How the audit works](research/audit.md) · [Mathematical proof](PROOF.md)

**Research software, not a clinical decision-making tool.** Use Python 3.10+ with the standard library. The examples are mathematical fixtures. Never use the output to adjust alarms, care or oxygen delivery.

## Three minutes with a mathematical fixture

Download and extract the [v0.1.0 source](https://github.com/TheCrazyDept/rebound/archive/refs/tags/v0.1.0.zip) or use a checkout. Run these commands from the root. The [standalone download](https://github.com/TheCrazyDept/rebound/releases/tag/v0.1.0) also runs the demo without a checkout. Substitute its path for `rebound.py`. The CSV files are in the [examples directory](examples/).

```sh
python3 rebound.py demo
python3 rebound.py audit examples/example.csv --step 1 --request query.csv
python3 rebound.py compare examples/example.csv examples/reference.csv --step 1 --disjoint
python3 rebound.py audit examples/example.csv --step 1 --answers examples/answer.csv
```

The example has 17 unresolved seconds. Both simple fills give 2. The true range under the model is 1 to 3. Only seconds 61 and 153 can change it. The comparison with a fixed count of 2 gives −1 to +1. The example answer fixes the first unknown to H and the second to L, producing 3 even with 15 seconds still unknown. This is a logic demonstration only. Request creation uses a new file and refuses to overwrite. The supplied answer is bound to the exact bytes of example.csv, including line endings.

## Audit an authorised recording

One file per recording per continuous analysis window. Do not combine infants. Remove identifiers. Keep files, outputs, audit IDs and manifests local. Choose the grid and endpoint independently of the result. Use original elapsed seconds. Do not collapse gaps. Check device units, averaging, marker codes and quality rules before preparing a file.

```sh
python3 rebound.py audit export.csv --step 2 --threshold 80 --duration 60 --request gaps.csv
python3 rebound.py audit export.csv --step 2 --threshold 80 --duration 60 --json --proofs
python3 rebound.py audit export.csv --step 2 --threshold 80 --duration 60 --answers reply.csv
```

- CSV header `second,spo2`. Use a non-negative integer timestamp at the **start** of every bin and a percentage in (0,100]. Blank, NA, NaN, ? or skipped bins mean unknown. Map device-specific invalid entries including zero and out-of-range sentinels to missing first. Reject off-grid or unsorted input. Known duplicates must agree numerically. Ignore missing duplicates when a valid value exists. A conflict makes the entire bin unknown even if both are below the threshold.
- An observation denotes one indivisible bin of `--step` seconds. The default window runs from the first timestamp through the end of the last bin. Use `--start` and `--until` for known earlier or later grid boundaries including missing edges. They must enclose the supplied rows. The stop is exclusive. Do not claim observation beyond the actual recording. For irregular clocks, make a documented mapping into bins first. Do not silently round timestamps.
- Or supply a preclassified CSV with `state,units` and positive integer run lengths measured in bins. L is below the cutoff, H is at or above it, ? is unresolved. Times are relative to zero. The threshold option does not reclassify runs. This format avoids manufacturing numeric observations when an archive supplies classifications only.
- Count within the window, clipped on both edges. By default a single H ends a run. For a different endpoint set `--recovery 10` to require at least ten consecutive non-low seconds for separation. Earlier short interruptions count toward elapsed span between the first and last low bin. Both minimum durations round up to whole bins. Use 61 seconds for strictly longer than 60 on an integer grid. Defaults are research examples. Window counts cannot safely be added across arbitrary cuts.
- For a change use `compare A.csv B.csv --step 1 --disjoint` only if the windows share no observations or unknown positions and use comparable coverage, clocks, units and endpoints. The program checks lengths, not biological identity or overlap. It computes the full interval for B minus A. An interval touching zero does not prove a strict change. Overlapping windows or different analyses of the same sample require joint bounds, outside this tool.
- For a complete source you can just count directly. Requests matter if retrieval is selective. Each row requests a half-open interval [start, stop) in seconds. Return a **copy** with H or L from the same source and identical grid, or ? where unavailable. Subdivide a row into contiguous rows with the same audit ID when its status varies. Cover exactly every requested unit in sorted order. Never substitute guesses. Keep the input file unchanged. The ID ties replies to bytes and settings, it cannot verify provenance or identity. With a partial reply the remaining intervals are given in JSON. To recheck, update the full original reply.
- `--json` includes exact extrema, simple fills, uncertain regions and edge flags. `--proofs` adds counterfactual binary plans in **bins**, formatted as [repeat count, list of runs]. They demonstrate attainable endpoints only. Keep the original mask for support. No interpolation, probability of occurrence, clinical judgement or recovery of physiology is provided.

## What the guarantees cover

Every missing bin is independently allowed either classification. The two uniform choices can agree because merging two long runs reduces the count, while joining two short runs increases it. The core algorithm separates regions at known recoveries and finds attainable endpoints in time linear in the compressed runs. The observed-low range counts only runs with at least one known low. The more restrictive sensitivity also assigns each entire gap one state. Its dynamic program retains counts by unfinished run length, capped at the required minimum, and observed-low status. It only applies to one-bin recovery. This diagnostic can be slower than the unrestricted scan. Recompute assumptions explicitly. Tighter assumptions may exclude the real answer.

Only for one-bin recovery, the fixed request is the unique smallest set of unresolved **bins** sufficient to guarantee the unrestricted count before any answers are known. It need not minimise file reads, staff time or intervals. Adaptive requests could stop earlier. This guarantee concerns the number only, not the location, length or identity of events. A point count can be fixed even with zero support if the whole window is too short. The software identifies entirely unobserved inputs. Do not treat a point count as evidence that the recording is usable.

For a pipeline, put this directory on the Python import path, or add the .pyz to sys.path in a clean interpreter. Use `from rebound import analyse` then `analyse([('L', 30), ('?', 1), ('L', 30)], step=2)`. Keys include counts, restricted, request, missing_seconds and uncertain_blocks. Results use seconds except fields explicitly labelled bins. For large inputs segment only at a documented recovery and preserve window boundaries. CSV parsing compresses streaming input, with memory proportional to the number of runs. Do not mix similarly named modules in the interpreter.

## Inspect and verify

See [PROOF.md](PROOF.md) and [ESSENTIAL.md](ESSENTIAL.md) for the two central arguments. The optional small logical explanation routine in influence.py is limited to 512 units and 12 unknowns. It is separate from the scalable fixed request. See [INFLUENCE.md](INFLUENCE.md). To test the source in this directory use a normal interpreter with assertions enabled.

```sh
python3 -B -m unittest discover -v
python3 build.py
python3 -I -S dist/rebound.pyz demo
python3 -I -B check_ranges.py dist/rebound.pyz
REBOUND_EXHAUSTIVE=1 python3 -B -m unittest discover -v
```

The source package contains only software and abstract tests. A future adopter should first reproduce local endpoint semantics on known recordings, validate a paired original and export under institutional governance and compare against their existing process. No independent adoption or bedside benefit has been demonstrated.

The [comparison script](check_ranges.py) imports the supplied archive. Use only a build you trust. The [hourly uncertainty study](research/uncertainty/README.md) has its own tests and is separate from the versioned oxygen program.

[Compare against your own archive](CONTINUE.md) · [Return to REBOUND](README.md)
