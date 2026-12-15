# How to read and reproduce the measurements

[Overview](README.md) · [Results and trade-offs](FINDINGS.md) · [Historical protocol](archive/heterogeneous-inference/docs/methodology.md)

## Machine and runtime

| Component | Current series |
|---|---|
| Internal GPU | GeForce RTX 4060 Laptop GPU, 8 GB GDDR6, CUDA0 |
| External GPU | Radeon RX 6900 XT, Navi 21 / RDNA2, 16 GB GDDR6, RADV Vulkan2 over Thunderbolt 4 |
| CPU and memory | Intel Core i9-13900H, 6 performance + 8 efficiency cores, 20 threads, 46.67 GiB OS-visible RAM |
| System | Arch Linux x86-64, kernel 7.3.6-arch1-2, model storage on Samsung 990 PRO / ext4 |
| Build | Upstream [llama.cpp b13115](https://github.com/ggml-org/llama.cpp/commit/98c7da3730c48714ded9bb79cc74da276cebf0a0), Release, CUDA compiler 13.5.37, CUDA, Vulkan and HIP built |
| Measured path | CUDA followed by RADV Vulkan. No performance inference for HIP or other backend combinations. |
| Server SHA-256 | `d402b5b41e59404a8b9ed9e44c15f423ca1053c25bda4c3ce0689ce01a9813fb` |

The [earlier environment record](archive/heterogeneous-inference/docs/hardware.md) documents driver versions and host-staged CUDA to Radeon transfers. Its microbenchmarks provide context for minimizing device crossings. Exact driver and Mesa versions were not independently pinned here for every b13115 row. These end-to-end runs cannot isolate the cost of Thunderbolt, one driver or one kernel.

## From predicted fit to a qualified curve

1. **Estimate per card.** Sum GGUF weights, growing KV, recurrent state, compute graph, projector or drafter, and runtime overhead. Enumerate legal layer cuts. Start with F16 keys and values. Try Q8_0 values where memory buys a larger context, better placement or fewer CPU experts. Reserve space for the observed change from ready to active work, including Vulkan scratch. A cold planning target was at least `max(512, 400 + 32 + estimated growth)` MiB free per GPU.
2. **Screen.** Check actual loading and a 2.25 s ready hold with at least 512 MiB free on each card. A persistent Radeon requested-minus-resident VRAM gap (eight consecutive positive samples) fails this screen. A successful screen only establishes startup fit. Recalibrate or back off when a prediction misses.
3. **Choose the work.** For conventional MoE, compare fixed 128K, 192K and 256K allocations, using GPU results or a guarded feasibility probe to guide the smallest practical routed offload. Larger 320K–512K Qwen4 trials require the ready floor and an initial probe. They stop after 8,960 positions and feature checks. Forecasts have no measured endpoint.
4. **Verify execution.** Check native layer assignments, target and draft KV, GPU state placement, CPU tensor overrides, active projector and drafter, loading mode and any lazy tensors. Require measured draft counters and at least one accepted draft over the curve when enabled. Confirm active telemetry, applicable correctness tests, clean shutdown, scope cleanup and port release.
5. **Publish by evidence.** A qualified row has its own passing full run on the listed target and runtime. Previously completed runs retained on this same build count once. Selected alternatives have their own results. Reusing settings with different weights, accessories or a different backend needs fresh validation. Availability in a menu has no role in the counts.

### Resource accounting

The monitor sampled at roughly 250 ms. Active research required at least 400 MiB free per GPU and zero sampled positive Radeon residency gap during work. Below 300 MiB triggered emergency shutdown. Free memory is device-wide. The Radeon gap and graphics translation table (GTT) memory belong to the run's scope. A large free reading can coexist with poor residency. These are experimental admission criteria, not guarantees against transient spikes.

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

The [workload manifest](data/workload.json) pins eight llama.cpp files, the prompt cue, image digests and seed. Revision `51b2562cd` supplies the **text corpus** even though b13115 executes it. Use [corpus construction](archive/heterogeneous-inference/tools/workload.py) and [fixture generation](archive/heterogeneous-inference/tools/vision_fixture.py) from the archive. They reproduce the current hashes. Older replay defaults and qualification rules remain specific to that archive.

* Split each file in source order into 80-line chunks, shuffle together with Python seed 731 and join with blank lines. Tokenize with special tokens for text and without them for vision. Repeat the token sequence as necessary. Replace the end of each 512-position probe with the tokenized cue. For vision, seed the slot with the first image, appending `\n\nReference material:` for Inkling. Count the measured seed positions, keep image cache reuse and check that text cuts retokenize consistently.
* Allocate one native context aligned to 256 positions. Start at 8,192 occupied positions. Include 25% if it reaches 16,384, then 50%, 75% and near. Near uses 85/90/92/94/95% for allocations below 64K, from 64K, 96K, 128K and 160K respectively. Round down and cap at allocation minus 4,096. For 256K, near starts at 249,036.
* Build each canonical prefix with `n_predict=0`. Use raw `/completion`, slot 0, cached prefix, greedy temperature 0, seed 731, `ignore_eos=true`, `n_predict=256` for the timed pair. Require exact cache reuse, 512 newly processed text positions, 256 output tokens and stop type `limit`. Exclude truncation, shift, cache restoration and image encoding. Repair the prefix through the probe outside timing before building further. Allow five seconds between requests.
* **Local PP = 512,000 / prompt_ms** and **TG = 256,000 / generation_ms**, in tokens/s. TG counts all 256 outputs, which can differ from a server rate using 255 intervals. Local PP measures adding text to an occupied slot. Cold prefill, cumulative prefix building, time to first token and client latency answer different questions.
* All full runs include cold chat tests for a recent code branch, earlier key selection and ordered integers 1–24, plus reset and, for vision, opposite right-hand colors in swapped diagrams. There are 61 legacy fulls with bounded greedy checks and 165 with versioned model-aware final-answer validation. The latter distinguishes reasoning from final text and records feature outcomes separately. Preliminary runs have feature checks only. These tests establish basic execution and formatting. They cannot establish general quality, visual grounding or long-range recall.

Each point is a single measured pair. Prefix content, accepted drafts and system load can vary. Curves need not be monotonic. Compare identical occupied depths and inspect changes in cut, projector, pipeline, offload and draft settings. Results describe one host and selected successful layouts, without confidence intervals, concurrency tests or an exhaustive global optimum.

## Reconstruct a layout

Python 3.10+ and the standard library suffice for the offline tools. Run from the repository root.

```sh
python3 tools/report.py --check
python3 tools/report.py
python3 -B tools/layout.py b282b812 --cuda CUDA0 --radeon Vulkan2
```

The first command verifies dataset structure, depth geometry, resource bounds, acceptance and timing arithmetic and checks generated files. The second rebuilds the CSV, family tables, preliminary table and figures. The third **only prints** a server command for a qualified ID. It assumes a local `models/<model>/` directory with the matching filenames and both shards where applicable. Check the [asset manifest](data/assets.json) and use `llama-server --list-devices` to identify physical cards. Avoid selecting an integrated GPU or a Vulkan alias of the RTX. Clear inherited backend tuning variables before applying the recorded ones.

Common settings are one slot, six threads, batch 512, microbatch 128, Flash Attention on, direct I/O, automatic fitting off, context shifting off and server RAM prompt cache disabled. Cyber Tiel sets 14 batch threads. Qwen4 enables lazy loading. Draft KV follows the target. Vulkan uses `GGML_VK_DISABLE_HOST_VISIBLE_VIDMEM=1`. The output is pinned to Radeon for serial layouts. The remaining 26 Inkling configurations use layer pipelining.

A cut A:B means A logical units on CUDA then B on Radeon, including output. Use split weights `2A−1,2B+1` so the boundary lies half a unit before the cut. For 13:29 this gives `-ts 25,59`. Verify the realized assignment. CPU overrides select zero-based routed gate/up/down tensors only. Keep attention, router, shared experts, recurrent state, KV, output and prediction head on GPU. A CPU expert count alone cannot identify the blocks.

The printer combines tensor overrides in one argument to avoid a deprecated repeated flag. Original native logs confirmed the selected expert blocks. The printed command reconstructs placement, omitting monitoring, admission controls and validation. It has not been live-tested here. Start with more headroom on a different system.

## Public evidence and audit limits

* [Qualified JSON](data/qualified.json) and [preliminary JSON](data/preliminary.json) contain one record per measured configuration. Use the first eight characters of `config_id` from the tables or the full ID in [CSV](data/checkpoints.csv). The CSV contains qualified pairs only. Times are milliseconds, allocations and free memory are MiB, and `end` includes the 768-position pair.
* `assets` maps active roles to manifest keys. Size is in bytes. `head_sha256` covers the first 4 MiB. Only `content_sha256` identifies an entire file. Match publisher, variant, size and digest together. Some original runs lack full file hashes.
* `checks` lists separately recorded outcomes. Legacy reset and image checks were part of the measured sequence. Missing graph split counts are unknown. `alternative` distinguishes the additional Qwen4 choices. Each `receipt_sha256` fingerprints its original result file. The [controls](data/controls.json) preserve six independent comparison curves and one failed screen separately.
* Publication checks matched all 319 profile hashes to original results, compared phase times to native request records, checked layer assignments and routed overrides in server logs and examined 601,382 telemetry rows for resource violations. The export excludes raw server logs, machine paths, complete response transcripts and private monitoring records. The public validator can recompute the reported rates and tables but cannot independently authenticate omitted source files.
