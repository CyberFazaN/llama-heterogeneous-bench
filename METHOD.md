# How to read and reproduce the measurements

[Overview](README.md) · [Results and trade-offs](FINDINGS.md) · [Historical protocol](archive/heterogeneous-inference/docs/methodology.md)

## Machine and runtime

| Component | Current series |
|---|---|
| Internal GPU | GeForce RTX 4060 Laptop GPU, 8 GB GDDR6, CUDA0 |
| External GPU | Radeon RX 6900 XT, Navi 21 / RDNA2, 16 GB GDDR6, RADV Vulkan2 or HIP ROCm0 over Thunderbolt 4 |
| CPU and memory | Intel Core i9-13900H, 6 performance + 8 efficiency cores, 20 threads, 46.67 GiB OS-visible RAM |
| System | Arch Linux x86-64, kernel 7.3.6-arch1-2 (b13115) or 7.3.8-arch1-1 (b13319), model storage on Samsung 990 PRO / ext4 |
| Earlier build | Upstream [llama.cpp b13115](https://github.com/ggml-org/llama.cpp/commit/98c7da3730c48714ded9bb79cc74da276cebf0a0), Release, CUDA compiler 13.5.37, CUDA, Vulkan and HIP built |
| Later build | [llama.cpp b13319](https://github.com/ggml-org/llama.cpp/commit/6db3c5787faacdde60a9701c62ee6f317bb6f673), dynamic backends, HIP gfx1030 with Q8_0/Q8_0 Flash Attention support |
| Measured paths | CUDA then Vulkan on b13115, CUDA then HIP or Vulkan on b13319 |
| Server SHA-256 | `d402b5b41e59404a8b9ed9e44c15f423ca1053c25bda4c3ce0689ce01a9813fb` |

The server digest is shared. The backend bundles differ. Use the build, commit and artifact digest together. Six older b13115 records have no bundle digest. The [earlier environment record](archive/heterogeneous-inference/docs/hardware.md) documents driver versions and host-staged CUDA to Radeon transfers. Its microbenchmarks provide context for minimizing device crossings. Exact driver and Mesa versions were not independently pinned here for every b13115 row. These end-to-end runs cannot isolate the cost of Thunderbolt, one driver or one kernel.

## From predicted fit to a full measurement

1. **Estimate per card.** Sum GGUF weights, growing KV, recurrent state, compute graph, projector or drafter, and runtime overhead. Enumerate legal layer cuts. Start with F16 keys and values. Try Q8_0 values or symmetric Q8_0 where memory buys a larger context, better placement or fewer CPU experts. Reserve space for the observed change from ready to active work, including Vulkan scratch. A cold planning target was at least `max(512, 400 + 32 + estimated growth)` MiB free per GPU.
2. **Screen.** Check actual loading and a 2.25 s ready hold with at least 512 MiB free on each card. A persistent Radeon requested-minus-resident VRAM gap (eight consecutive positive samples) fails this screen. A successful screen only establishes startup fit. Recalibrate or back off when a prediction misses.
3. **Choose the work.** For conventional MoE, compare fixed 128K, 192K and 256K allocations, using GPU results or a guarded feasibility probe to guide the smallest practical routed offload. Larger 320K–512K Qwen4 trials require the ready floor and an initial probe. They stop after 8,960 positions and feature checks. Forecasts have no measured endpoint.
4. **Verify execution.** Check native layer assignments, target and draft KV, GPU state placement, CPU tensor overrides, active projector and drafter, loading mode and any lazy tensors. Require measured draft counters and at least one accepted draft over the curve when enabled. Confirm active telemetry, applicable correctness tests, clean shutdown, scope cleanup and port release.
5. **Classify the evidence.** A passing full establishes a measured curve for the exact target, settings and build. A focused experiment can complete every checkpoint and still fail a later acceptance criterion. Transferring a layout, changing weights or exposing a launcher option grants no independent result.

## Evidence classes

The **438 completed full measurements** are distinct by result digest. We matched configuration IDs, exact settings and digests against the current profile collection and the December HIP research profiles. The latter include alternatives outside the launcher. Each row has one evidence class. Study role is independent.

| Evidence | Full curves | Basis |
|---|---:|---|
| Qualified | 375 | Matching qualified profile in either collection. The 300 current full profiles and 149 campaign full profiles overlap by 74 records. |
| Frontier | 3 | Additional best passing allocations from the HIP GPU capacity study, without a corresponding qualified profile in those collections. |
| Research | 46 | Other completed measurements, including earlier layouts and alternative placements. No current profile qualification claimed. |
| Control | 12 | Focused comparisons or feature acceptance runs without a matching qualification in those collections. |
| Diagnostic | 2 | Bounded Qwen4 symmetric-Q8 investigations. |

**Capacity selection** is a publication rule. Include qualified records except the two matched Qwen3.8 controls (`0b7fb1fe`, `355383b3`). Also include the three independently documented Qwen4 HIP best passes (`93c4b7af`, `84b909d8`, `7c79800a`). This gives **376 eligible rows**. The resulting maxima describe measured study coverage. They do not imply profile promotion, optimality or validation up to the last allocated position.

On b13115 Vulkan, `f127ad9a` completed all five points. From 8,192 to 49,152, Radeon free memory dropped 81.51 MiB during prefix building and 81.26 MiB during local work. Both exceeded the 50 MiB diagnostic criterion. Keep the [measurements](data/controls.json) for comparison only. The b13319 HIP diagnostic `a55d7550` had a different growth pattern. Its 98,304-position test alone establishes no larger capacity. Independent HIP capacity runs have their own results.

The **117 preliminary probes** are separate. They cover the initial pair through 8,960 positions only. Screens and forecasts have no full curve.

The [service study](SERVING.md) and [CPU Vision measurements](CPU-VISION.md) are separate b13319 datasets. None contributes a full curve, capacity candidate, preliminary probe or new qualification. A reference to a qualified layout identifies the starting settings only.

| Study | Unit | Coverage |
|---|---|---|
| Parallel service | 45 attempted cases | 44 completed bounded workloads including two early pilots, one startup failure. Some workloads deliberately provoke request errors. |
| Single-slot switching | 8 exploratory cases | 76 turns with independent session keys |
| Controlled diagnostics | 3 fresh processes | Two common occupied depths per arm, six measured text pairs in total |
| CPU Vision serving | 2 implementation checks | One native MTP and one external DSpark configuration |

### Resource accounting

The monitor sampled at roughly 250 ms. Full-curve research required at least 400 MiB free per GPU and zero sampled positive Radeon residency gap during work. Below 300 MiB triggered emergency shutdown. Free memory is device-wide. The Radeon gap and graphics translation table (GTT) memory belong to the run's scope. A large free reading can coexist with poor residency. These are experimental admission criteria, not guarantees against transient spikes.

A Linux cgroup limited charged RAM to 16 GiB plus the cache allowance plus 512 MiB, with scope swap disabled. Mandatory RAM had a 16 GiB budget and a stop threshold above 16,128 MiB. System MemAvailable had to stay at or above 16 GiB. Swap use, OOM or missing required observations invalidate a run.

```text
clean file = max(0, active_file + inactive_file - file_dirty - file_writeback)
reclaimable = max(0, clean file - protected mapped weights - pinned memory)
external = scoped AMD GTT + 1,024 MiB NVIDIA driver allowance
total = memory.current + external
mandatory = total - reclaimable
```

During load the full charge counts until placement is parsed. Afterward the deduction is capped at the cache allowance plus 1 GiB. Qwen4 uses an 11,264 MiB allowance for the standard lazy per-layer embedding table. Other rows have zero allowance. Only eligible clean pages actually charged qualify. CPU experts, pinned buffers and required host tables remain mandatory. Peak total, peak reclaimable and peak mandatory can occur at different times.

## Unified Context Benchmark v1

The [workload manifest](data/workload.json) pins eight llama.cpp files, the prompt cue, image digests and seed. Revision `51b2562cd` supplies the **text corpus** for both runtime versions. Use [corpus construction](archive/heterogeneous-inference/tools/workload.py) and [fixture generation](archive/heterogeneous-inference/tools/vision_fixture.py) from the archive. They reproduce the current hashes. Older replay defaults and qualification rules remain specific to that archive.

* Split each file in source order into 80-line chunks, shuffle together with Python seed 731 and join with blank lines. Tokenize with special tokens for text and without them for vision. Repeat the token sequence as necessary. Replace the end of each 512-position probe with the tokenized cue. For vision, seed the slot with the first image, appending `\n\nReference material:` for Inkling. Count the measured seed positions, keep image cache reuse and check that text cuts retokenize consistently.
* Allocate one native context aligned to 256 positions. Start at 8,192 occupied positions. Include 25% if it reaches 16,384, then 50%, 75% and near. Near uses 85/90/92/94/95% for allocations below 64K, from 64K, 96K, 128K and 160K respectively. Round down and cap at allocation minus 4,096. For 256K, near starts at 249,036.
* Build each canonical prefix with `n_predict=0`. Use raw `/completion`, slot 0, cached prefix, greedy temperature 0, seed 731, `ignore_eos=true`, `n_predict=256` for the timed pair. Require exact cache reuse, 512 newly processed text positions, 256 output tokens and stop type `limit`. Exclude truncation, shift, cache restoration and image encoding. Repair the prefix through the probe outside timing before building further. Allow five seconds between requests.
* **Local PP = 512,000 / prompt_ms** and **TG = 256,000 / generation_ms**, in tokens/s. TG counts all 256 outputs, which can differ from a server rate using 255 intervals. Local PP measures adding text to an occupied slot. Cold prefill, cumulative prefix building, time to first token and client latency answer different questions.
* All full runs include cold chat tests for a recent code branch, earlier key selection and ordered integers 1–24, plus reset and, for vision, opposite right-hand colors in swapped diagrams. The dataset includes legacy bounded greedy checks and versioned model-aware final-answer validation. The latter distinguishes reasoning from final text and records feature outcomes separately. Preliminary runs have feature checks only. These tests establish basic execution and formatting. They cannot establish general quality, visual grounding or long-range recall.

Each point on a full curve is a single measured pair. Prefix content, accepted drafts and system load can vary. Curves need not be monotonic. Compare identical occupied depths and inspect changes in cut, projector, pipeline, offload and draft settings. The curves describe one host and selected successful single-slot layouts, without confidence intervals or an exhaustive search.

## Service measurements

For the December 23 exploration, use the [case record](data/service.json) to select a base layout from the full dataset. Keep the recorded model and placement but use b13319 for every service process, including Vulkan. Set explicit `-np`, `-c`, `--kv-unified` or `--no-kv-unified`, `--cache-ram` (MiB), `--cache-idle-slots` or its negative form, and continuous batching as recorded. Only the capped case uses `--kv-unified-per-slot 4096`. Context shifting stayed off. Distinguish the startup pool, server ceiling and request occupancy. The exploratory workloads did not enforce the qualification reserves above.

* Use streaming raw completions at temperature zero, seed 103. Build independent synthetic documents from an early verification key, repeated filler token IDs trimmed to length and a task suffix. Tokenize components without added special tokens. The deep Qwen4 and single-slot MTP checks use rendered chat wrappers with thinking disabled. Measure TTFT to the first nonempty text fragment and wall time to completion. The two early pilots could stop on a leading newline. Keep their results separate.
* For equal workloads, request a list of integers on distinct 768-position inputs with prefix reuse disabled and a 72-token limit. Submit sequentially, erase slot state and resubmit identical request bodies together using a client barrier. The cohort clock starts before dispatch and ends with the last completed request. The [paired export](data/cohorts.csv) includes only complete matched groups from the revised protocol. Slot count and submitted request count can differ. These single observations do not measure steady-state throughput.
* For one-slot switching, run A, extended A, B, extended A, B, C, extended A, C. Keep each session's token prefix stable, extend A by eight positions and request up to 24 output tokens. Read `cache_n` and `prompt_n` alongside native saves, loads and evictions. Pair prelaunch events to the subsequent slot task. Explicit file operations have separate wall clocks. Prompt-cache byte limits, serialized peaks and host charges measure different things.
* The December 24 [diagnostics](data/vision.json) use the text protocol at only 8,192 and 24,576, including the five-second cooldown. Compare HIP relative to Vulkan without a projector, then HIP with CPU attachment relative to bare HIP. Hold target, KV, cut, scheduling, build, batch, load, generation policy and workload fixed. Only the backend pair changes Radeon device alias and required Vulkan environment. Keep the CPU attachment separate from the text configuration ID. Compute Δ as measured minus reference and percent as 100 × Δ / reference. Smoke requests never enter these deltas.
* For CPU Vision, identify the CPU tower and compute owner in native logs. Pair dispatch and output embedding timestamps within the cold request. Retain the native prompt window and client wall time separately. The earlier image-seeded curves cannot supply a no-projector control.

Publication checks joined service base receipts by digest, verified startup geometry, compared request events and cache transitions with native logs, replayed diagnostic checks offline and inspected 9,824 telemetry samples across these 58 processes. Raw transcripts, state files and private logs stay outside the release. The public tools reproduce aggregates and figures from extracted measurements. Exact native replay requires the original inputs and environment.

## Reconstruct a layout

Python 3.10+ and the standard library suffice for the offline tools. Run from the repository root.

```sh
python3 tools/report.py --check
python3 -B tools/test_public.py
python3 tools/report.py
python3 -B tools/layout.py b282b812 --cuda CUDA0 --radeon Vulkan2
python3 -B tools/layout.py e3246a08 --radeon ROCm0
```

The first command verifies dataset structure, depth geometry, resource bounds, acceptance and timing arithmetic and checks generated files. The tests check layout commands, malformed records and relative documentation links. Running the generator without `--check` rebuilds CSVs, tables, figures, marked Markdown sections and the offline HTML from [its template](tools/explorer.html.in). The layout commands **only print** server arguments for a full measurement ID, including controls for inspection. The printer defaults to the recorded devices and rejects a different backend. It prints expected asset fingerprints because different revisions can share filenames. It assumes a local `models/<model>/` directory with the matching filenames and both shards where applicable. Check the [asset manifest](data/assets.json) and use `llama-server --list-devices` to identify physical cards. Avoid selecting an integrated GPU or a Vulkan alias of the RTX. Clear inherited backend tuning variables before applying the recorded ones.

Common settings are one slot, six threads, batch 512, microbatch 128, Flash Attention on, direct I/O, automatic fitting off, context shifting off and server RAM prompt cache disabled. Cyber Tiel sets 14 batch threads. Qwen4 enables lazy loading. Draft KV follows the target. Vulkan uses `GGML_VK_DISABLE_HOST_VISIBLE_VIDMEM=1`. HIP runs omit this Vulkan setting. The output is pinned to Radeon for serial layouts. The remaining 26 Inkling configurations use layer pipelining.

A cut A:B means A logical units on CUDA then B on Radeon, including output. Use split weights `2A−1,2B+1` so the boundary lies half a unit before the cut. For 13:29 this gives `-ts 25,59`. Verify the realized assignment. CPU overrides select zero-based routed gate/up/down tensors only. Keep attention, router, shared experts, recurrent state, KV, output and prediction head on GPU. A CPU expert count alone cannot identify the blocks.

The printer combines tensor overrides in one argument to avoid a deprecated repeated flag. Original native logs confirmed the selected expert blocks. The printed command reconstructs placement, omitting monitoring, admission controls and validation. It has not been live-tested here. Start with more headroom on a different system.

## Public evidence and audit limits

* [Full measurements](data/full.json) and [preliminary JSON](data/preliminary.json) contain one record per measured configuration. Use the first eight characters of `config_id` from the tables or the full ID in [CSV](data/checkpoints.csv). The CSV contains all full-run pairs with evidence and capacity flags. Times are milliseconds, allocations and free memory are MiB, and `end` includes the 768-position pair.
* `assets` maps active roles to manifest keys. Size is in bytes. `head_sha256` covers the first 4 MiB. Only `content_sha256` identifies an entire file. Match publisher, variant, size and digest together. Some original runs lack full file hashes.
* `checks` lists separately recorded outcomes. Legacy reset and image checks were part of the measured sequence. Missing graph split counts are unknown. See the [data dictionary](data/README.md) for fields and joins.
* Public data combines the December b13115 qualification set, b13319 Radeon and GPU capacity studies, Qwen reintegration and the 18 December comparative analysis. It retains all 313 distinct results from that analysis, additional full HIP runs, the earlier model series and matched controls. This is a curated set of successful measurements with selected negative evidence. It does not enumerate every search or failed attempt. Each SHA-256 refers to the original result file before redaction.
* Publication checks matched original result digests, compared timings against native requests, checked layer assignments and routed overrides in server logs and examined 1,093,913 telemetry samples for resource violations. All 984 matched-depth rows agreed with the original Qwen comparison on rates and matching flags. Raw logs, transcripts and private monitoring records remain outside this repository. The public validator recomputes rates and derived files but cannot independently authenticate omitted evidence.
