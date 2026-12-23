# Parallel requests and switching agent sessions

[Overview](README.md) · [Service records](data/service.json) · [Paired workloads](data/cohorts.csv) · [Offline explorer](heterogeneous-inference-showcase.html#service) · [CPU Vision](CPU-VISION.md)

Choose the number of **simultaneously active requests** first. A local agent waiting for a tool or a human may only need its history back later.

| Workload | Starting point | What to budget |
|---|---|---|
| Several long conversations taking turns | One Fixed slot with bounded RAM caching | The longest live turn including output, plus host space for both incoming and outgoing snapshots |
| Independent jobs with predictable lengths | Fixed slots with continuous batching | One partition per active job, including room for generation |
| One long input and variable short jobs | Unified KV with admission control | Total live cells across requests, generated tails and padding. Queue overflow and latency-sensitive work separately |

These are exploratory b13319 observations on the [two-GPU host](METHOD.md#machine-and-runtime). All targets here are Unsloth UD-IQ4_XS. Each case kept its reference weights, layout, cache precision, batch and context argument. Vulkan layout IDs refer to earlier b13115 curves. All service comparisons below use the new b13319 processes. The [measurement procedure](METHOD.md#service-measurements) differs from a capacity run.

## Completion time and individual latency

Read each cell **sequential → simultaneous** on the same server. Each request processes 768 fresh positions and generates 72 tokens. Output/s divides all generated tokens by group wall time including prefill. Native TG is the median per-request generation rate in tokens/s, using 71 decode intervals. TTFT is median time to first streamed text, measured from each submission. Sequential requests start their clocks only when submitted.

<!-- cohorts -->
| Case | Requests | Group s | Output/s | Native TG | TTFT s |
|---|---:|---:|---:|---:|---:|
| Qwen3.8 HIP · one slot | 2 | 8.62 → 8.64 | 16.70 → 16.67 | 23.04 → 23.01 | 1.23 → 3.39 |
| Qwen3.8 HIP · Fixed 2 | 2 | 8.61 → 5.87 | 16.72 → 24.52 | 23.05 → 20.80 | 1.23 → 2.43 |
| Qwen3.8 HIP · Unified 2 | 2 | 8.62 → 5.73 | 16.71 → 25.12 | 22.99 → 20.86 | 1.22 → 2.33 |
| Qwen3.8 HIP · Fixed 2 + RAM | 2 | 8.67 → 5.86 | 16.61 → 24.58 | 23.04 → 20.78 | 1.25 → 2.42 |
| Qwen3.8 HIP · Unified 2 + RAM | 2 | 8.67 → 6.01 | 16.61 → 23.96 | 23.03 → 20.66 | 1.25 → 2.55 |
| Qwen3.8 HIP · Unified 4 + RAM | 4 | 17.41 → 9.44 | 16.54 → 30.51 | 23.04 → 16.18 | 1.28 → 4.90 |
| Qwen3.8 HIP MTP · Unified 2 + RAM | 2 | 5.43 → 4.21 | 26.50 → 34.20 | 51.26 → 44.26 | 1.33 → 2.58 |
| Qwen4 Vulkan · Unified 4 + RAM | 4 | 6.57 → 4.59 | 43.87 → 62.73 | 70.05 → 35.20 | 0.62 → 2.50 |
| Qwen4 HIP MTP · Unified 2 + RAM | 2 | 2.68 → 2.21 | 53.71 → 65.06 | 104.02 → 79.71 | 0.66 → 1.30 |
| Qwen4 HIP MTP · Fixed 4 | 4 | 5.36 → 4.17 | 53.70 → 69.14 | 102.10 → 42.94 | 0.64 → 2.40 |
| Qwen4 Vulkan CPU experts · Unified 2 + RAM | 2 | 4.04 → 3.12 | 35.64 → 46.12 | 61.67 → 50.57 | 0.87 → 1.71 |
<!-- /cohorts -->

![Four Qwen3.8 requests finish sooner together while individual generation slows and first text arrives later.](results/parallel.svg)

For the four Qwen3.8 jobs, median request duration rose from 4.36 to 9.34 seconds. Choose concurrent submission when finishing the group matters more than responsiveness. The Qwen3.8 two-slot Fixed control with continuous batching **disabled** took 8.64 s with a 3.96 s median TTFT. This scheduling change alone removed most of the group gain in that pair.

Equal work can hide long waits. With three uncapped Unified slots, a 28,672-position Qwen3.8 input ran alongside 1,536- and 3,072-position inputs. The short requests took 48.34 and 51.27 s to first text. All three returned the expected first-line keys. Continuous batching provided no short-job latency guarantee.

## Pools, ceilings and memory

With an explicit context, Fixed partitions the pool. On this build, padding each partition to a multiple of 256 can change the total. Qwen4 Vulkan text (`9a450aab`, 12:30, F16/Q8) requested 169,984 and actually allocated **170,496** with three Fixed slots of 56,832. Unified lets one slot address the shared pool, subject to its ceiling. Multiplying that ceiling by the slot count overstates available cells.

Qwen3.8 HIP Q8/Q8 text (`733d8c8d`, 21:45) held 242,688 total positions. Target attention KV stayed at 2,518.12 / 5,539.88 MiB on RTX / RX. The table uses the same device order for reservations and sampled minimum free VRAM during work. RAM here means a 16,384 MiB prompt-cache limit.

| Slots | Ceiling | Recurrent MiB | Target compute MiB | Free MiB |
|---|---:|---:|---:|---:|
| Fixed 1 | 242,688 | 49.88 / 99.75 | 1,032.26 / 92.30 | 565 / 974 |
| Fixed 2 | 121,344 | 99.75 / 199.50 | 1,002.63 / 62.67 | 543 / 904 |
| Unified 2 + RAM | 242,688 | 99.75 / 199.50 | 1,032.26 / 92.30 | 513 / 872 |
| Unified 4 + RAM | 242,688 | 199.50 / 399.00 | 1,032.26 / 97.27 | 413 / 665 |

The four-slot memory row is the main two-request comparison case. The four-request supplement above had a different working minimum. The plot isolates slot counts and organization with **RAM caching off**.

![Constant attention KV, rising recurrent storage and different Radeon compute and free memory by organization.](results/slots.svg)

On Qwen3.8 Vulkan F16/F16 text (`f229816d`, 23:43, 156,160), Radeon free fell from 520 MiB with one slot to 360 MiB with two Unified slots. The active residency gaps were 14 and 15 MiB.

On Qwen4 Vulkan text, a one-slot control reached 650 MiB free on Radeon, with a 20 MiB active residency gap and 71 MiB peak scoped GTT. Four Unified slots with RAM reached 169 MiB free, a 31 MiB gap and 426 MiB GTT. This fell below the full-curve reserve. GTT can include staging and driver allocations. These counters do not isolate a migration penalty.

### Speculation, expert offload and media

Qwen4 HIP MTP (`c29ed35c`, 13:29, Q8/Q8) requested 165,888 positions throughout. Radeon target attention KV was 1,204.88 MiB, plus 301.22 MiB index KV. Draft KV and index added 172.12 and 43.03 MiB. The **compute** reservations varied sharply.

| Organization | Ceiling | RX target / draft compute MiB | RX free in work MiB | Concurrent drafts accepted / proposed |
|---|---:|---:|---:|---:|
| Unified 2 + RAM | 165,888 | 243.44 / 241.90 | 209.51 | 94 / 94 |
| Fixed 4 | 41,472 | 128.03 / 127.91 | 347.55 | 188 / 188 |
| Unified 4 + RAM | Never served | 470.93 / 469.40 requested | — | — |

The last process exited with an allocator out-of-memory error during draft graph reservation. It released its resources. Reducing slots or accepting shorter Fixed partitions worked here. The successful cases had little headroom. Neither establishes safe operation at the allocated limit.

* **Dense MTP.** Qwen3.8 HIP F16/Q8 (`09e6b8d5`, 23:43, 148,480) accepted 93/95 drafts in both two-request groups on Unified + RAM.
* **Routed experts.** Qwen4 Vulkan F16/Q8 (`85e27f04`, 12:30, 196,608) kept block 12's gate, up and down expert tensors on host, totaling 416 MiB. The lazy mapped table was separate. KV stayed on GPU. The two-slot run also performed RAM restores, so its host peak of 4,286 MiB includes more than the expert tensors.
* **GPU projectors.** Qwen4 Vulkan Vision (`3837dd46`, 125,184) and MTP + Vision (`1781007b`, 77,824) served concurrent opposite-color requests on two Unified slots. Both cold 403-position inputs in each case gave exact answers. The short MTP replies accepted zero drafts. A separate ten-word color test accepted 11/18. These requests establish compatibility only. They do not prove simultaneous projector execution or a speed gain.

All 28 structured chat checks passed. Raw key probes sometimes missed even on a Qwen4 one-slot control. In 14 post-pilot cancellation tests the client closed the stream after first text. The next request completed on the same slot in all 14 cases, but three Qwen4 replies missed the first-line key check. The dataset preserves first-line and exact checks separately. A correct ticket on a short chat test cannot establish general isolation or answer quality.

## One slot with RAM caching

Resend a stable token prefix when an agent returns. A resident prefix can be reused with RAM disabled. When B replaces A, the scheduler can save A in host RAM and later restore it into the same slot. The [server implementation](https://github.com/ggml-org/llama.cpp/blob/6db3c5787faacdde60a9701c62ee6f317bb6f673/tools/server/server-context.cpp) saves the outgoing prompt before looking up the incoming one. With one busy slot, the separate idle sweep has no other sequence to save.

### Matched Qwen3.8 switch

One Fixed slot retained all 242,688 positions. Idle caching was off. Compare `q38-ram-off` with `q38-fixed-ram-idle-off`. Each cell gives cached / evaluated positions and TTFT.

| Turn | RAM disabled | 16 GiB ceiling |
|---|---:|---:|
| A cold | 0 / 6,144 · 8.21 s | 0 / 6,144 · 8.24 s |
| Resident A append | 6,012 / 140 · 0.52 s | 6,012 / 140 · 0.52 s |
| A after B | 0 / 6,152 · 8.12 s | 6,148 / 4 · 0.49 s |
| A after B and C | 0 / 6,152 · 8.16 s | 6,148 / 4 · 0.47 s |

On the first return, saving B took 108 ms and loading A took 106 ms, both inside TTFT. The resident append replayed 140 positions from a recurrent checkpoint. With RAM enabled, all four Fixed/Unified and idle on/off combinations reused 6,148 positions on both A returns. No idle saves occurred. Peak serialized state was 1,388 MiB in each. Mandatory host memory during the eight matched turns rose from 2,850 to 4,345 MiB with Fixed and idle off.

A separate B request with `cache_prompt:false` still incurred a 97 ms save and an 86 ms RAM load, then evaluated all 4,096 positions. Use `--cache-ram 0` to disable host caching. A load event by itself cannot establish how many positions were reused.

### Deep Qwen4 switch

One Fixed Vulkan text slot held 169,984 positions. A and B together needed 173,008 input positions after A grew. They took turns, with idle caching off and a 16 GiB RAM limit. In `q4-text-fixed-ram-deep`, B returned with exactly the same input length. A returned with eight more positions than its original cold input.

| Turn | Input | Cached / evaluated | TTFT s | Wall s |
|---|---:|---:|---:|---:|
| A cold | 99,000 | 0 / 99,000 | 65.293 | 65.336 |
| A resident append | 99,008 | 98,868 / 140 | 0.309 | 0.351 |
| B cold | 74,000 | 0 / 74,000 | 47.679 | 47.718 |
| A after B | 99,008 | 99,004 / 4 | 1.309 | 1.353 |
| B after A | 74,000 | 73,996 / 4 | 1.256 | 1.298 |
| C cold | 12,288 | 0 / 12,288 | 7.681 | 7.702 |
| A after B and C | 99,008 | 99,004 / 4 | 0.888 | 0.929 |
| C after A | 12,288 | 12,284 / 4 | 0.851 | 0.873 |

![Cold, resident and restored requests with cached and evaluated positions, first text and wall time.](results/switching.svg)

The first return to A spent 485 ms saving B and 717 ms loading A. The later return spent 109 ms saving C and 675 ms loading A. Peak serialized cache was 3,882 MiB and peak mandatory host memory reached 7,580 MiB. The cache ceiling does not predict total host consumption.

On **Qwen4 HIP MTP**, A returned after B with 12,292 cached and four evaluated positions in 0.300 s to first text. It accepted two of four drafts. The trace showed recurrent checkpoint restoration and a 16.516 MiB draft payload when saving the extended A. All 76 turns across eight switching cases preserved their keys. Four MTP responses used Markdown emphasis. State reuse did not guarantee identical formatting.

## Idle slots, eviction and exhaustion

* **Idle behavior.** With two slots and RAM enabled, Qwen3.8 Fixed kept 784 positions on A's slot after B ran. Unified cleared it. Both returns reused 777 of 781 positions, taking 0.373 and 0.506 s wall respectively. Clearing made cells reusable inside the GPU allocation. The Unified snapshot still showed only 513 / 874 MiB free. It did not return the KV buffers to the driver.
* **Too large to save.** With an 8 MiB budget the Unified server skipped oversized snapshots, cleared A and reprocessed all 781 positions. Separately, a 4,096 per-slot cap on this three-slot 242,688 pool allowed 4,080 input positions. The endpoint rejected 4,096 and 4,112 with HTTP 400 and shifting disabled.
* **Fits individually.** At 900 MiB on one Fixed slot, individual snapshots fit but saving B evicted A before lookup. Six saves, five oldest-entry evictions and zero restores left both A returns evaluating all 3,080 positions. The first took 4.398 s to first text. In a separate two-slot Unified rotation at 900 MiB, all three sessions also reprocessed all 768 positions on return. Allow room for the outgoing save while the desired snapshot is still present.
* **Idle competition.** Two Unified Qwen4 Vulkan slots shared 169,984 cells. On successive returns the server initially lacked space for 99,010 and 74,002 cells. Saving and clearing the other idle slot allowed successful retries in 696 and 504 ms. Each request evaluated four positions and returned the right key. The first error alone would misclassify the result.
* **Active competition.** Keeping B generating during A's return prevented that recovery. After replay and progressively smaller decode batches, both streams received code 500 for context exhaustion after about 81 s. A fresh 768-position key request succeeded on the same server. Per-slot caps alone cannot guarantee combined demand fits.

## Explicit disk snapshots

With a slot directory configured, the server exposed explicit save, erase and restore operations. Automatic switching left the observed directory empty. These measurements do not show automatic disk-backed caching. The following action times exclude the later request. Storage was local and warm.

| Case | File bytes | Restore s | Continuation s | Same input cold s |
|---|---:|---:|---:|---:|
| Qwen3.8 Fixed 1, RAM off | 684,869,680 | 0.258 | 0.661 | 8.332 |
| Qwen3.8 Unified 2, RAM off | 497,548,336 | 0.174 | 0.457 | 1.411 |
| Same snapshot after restart into slot 1 | 497,548,336 | 0.111 | 0.555 | 1.506 |
| Qwen4 MTP Fixed 1, RAM enabled | 471,003,816 | 0.175 | 0.342 | 9.137 |

The Unified file restored 771 positions. The 781-position request reused 764 and evaluated 17. The MTP file restored three recurrent checkpoints and a 16.535 MiB draft appendix. Its continuation accepted two drafts. Its cold control evaluated all 12,296 positions despite a RAM load. Only the RAM-off rows isolate the disk path from host caching. Both GPU media cases also recovered 399 of 403 positions after explicit file restore. No cross-build portability, cold-storage performance or long-running retention guarantee was tested.
