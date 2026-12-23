# Radeon execution and context scaling

[Overview](README.md) · [Method](METHOD.md) · [Architecture and offload](FINDINGS.md) · [Pair definitions](data/pairs.csv) · [Matched rates](data/matched.csv)

CUDA owns the first group of layers in every run. HIP and Vulkan refer to the **second** device, an external RX 6900 XT. Local PP measures 512 new text positions at a cached depth. TG measures the following 256 tokens. Prefix PP describes building the history itself. These rates serve different workload decisions.

## Same-build controls

The b13319 Unsloth UD-IQ4_XS text pairs hold the target, F16 cache, placement, slot size and benchmark fixed. Each backend can select its own graph. Rates below are tokens/s.

| Model · cut | Occupied | Vulkan PP / TG | HIP PP / TG | IDs, Vulkan then HIP |
|---|---:|---:|---:|---|
| Qwen3.8 · 23:43 | 8,192 | 422.62 / 22.64 | 506.90 / 22.08 | `3325b4a0` / `0b7fb1fe` |
| Qwen3.8 · 23:43 | 123,207 | 131.38 / 15.28 | 221.50 / 15.29 | same pair |
| Qwen4 · 13:29 | 8,192 | 861.84 / 63.88 | 997.07 / 50.12 | `429ff4b2` / `21dddc5c` |
| Qwen4 · 13:29 | 90,439 | 795.12 / 58.51 | 615.47 / 40.62 | same pair |

On [Qwen3.8](results/depth.svg), the last 24,903-position committed build interval took 146.52 s on Vulkan and 78.73 s on HIP. That difference matters for loading large documents even where interactive generation looks identical.

On [Qwen4](results/qwen4-depth.svg), Vulkan led every post-initial build interval. Native execution records show explicit selected key/value rows for sparse attention on Vulkan and a mask on HIP. Both stacks used masks for the main MTP comparisons. The text result therefore cannot predict the MTP gap. No individual kernel was traced. Even the Vulkan text baseline changed across versions, from 696.93 / 52.85 on b13115 to 795.12 / 58.51 on b13319 at 90,439.

A separate [32K Qwen3.8 diagnostic](CPU-VISION.md#controlled-text-and-memory-comparisons) used a 24:42 split. At 24,576 occupied positions HIP gained 96.59 tokens/s in local PP (+28.51% relative to Vulkan) and 0.09 in TG (+0.44%). The third arm added a CPU projector to the same HIP text workload. All three are two-depth observations outside the full-curve pair index.

### How cache savings translate into working memory

Qwen3.8 HIP text, fixed 131,072 positions and 23:43 split. Buffer sizes and sampled minima are MiB.

| K/V · ID | GPU KV | CUDA compute | Minimum free RTX / RX | PP / TG at 123,207 |
|---|---:|---:|---:|---:|
| F16/F16 · `0b7fb1fe` | 8,192 | 67.51 | 1,093 / 1,298 | 221.50 / 15.29 |
| F16/Q8_0 · `95beed03` | 6,272 | 310.01 | 1,447 / 2,375 | 217.66 / 15.32 |
| Q8_0/Q8_0 · `355383b3` | 4,352 | 569.01 | 1,789 / 3,929 | 226.17 / 14.43 |

Symmetric Q8 saved 3,840 MiB of cache, while CUDA compute reservation grew by 501.50 MiB. The last TG fell about 5.6%. At fixed Qwen4 98,304 on HIP, cache fell from 2,400 to 1,275 MiB and CUDA compute grew from 81.19 to 265.25 MiB (`21dddc5c` → `a55d7550`). Radeon free memory during prefix building fell only 0.48 MiB from 8,192 to 49,152 on HIP Q8, versus 81.51 on [b13115 Vulkan Q8](FINDINGS.md#how-much-does-mixed-kv-buy). The HIP path had already consumed much of its reserve early. Plan separately for load, active work and each card.

## Independently optimized configurations

The 18 December Qwen study paired b13115 Vulkan and b13319 HIP choices by weight release, mode and requested service tier. GPU comparisons use the largest passing scoped allocations found in bounded searches. Fixed tiers use the recorded primary choices. Other passing placements remain available as alternatives. Changing build, kernel, driver, KV, cut, projector or expert set prevents attribution to backend alone. **nokeepai changed first shard on HIP to v1.4**. Its cross-stack rows compare different weights.

### Qwen3.8 across six weight variants

Medians give one vote to each paired mode and weight. Changes are relative to the left-hand configuration at the common 8,192 checkpoint. Mixed means F16/Q8_0 and Q8 means Q8_0/Q8_0.

<!-- summary -->
| Reference → candidate | Pairs | Allocation | Prefix PP | Local PP | TG |
|---|---:|---:|---:|---:|---:|
| Vulkan F16 → HIP F16 | 24 | -5.50% | +12.71% | +17.58% | +1.00% |
| Vulkan mixed → HIP Q8 | 24 | +19.68% | +13.80% | +18.09% | -0.12% |
| Vulkan mixed → HIP mixed | 23 | -8.99% | +16.26% | +20.87% | -0.78% |
| HIP F16 → HIP Q8 | 24 | +61.50% | -1.85% | -1.05% | -0.80% |
| HIP F16 → HIP mixed | 23 | +18.25% | -0.30% | +0.16% | -0.10% |
| HIP mixed → HIP Q8 | 23 | +33.58% | -1.92% | -1.48% | +0.59% |
<!-- /summary -->

Vulkan allocated more at like precision in 46 of 47 pairs, with one tie. HIP Q8 exceeded Vulkan mixed in all 24. Across the 71 cross-stack comparisons only Unsloth IQ4_XS F16 vision shared all five points. The other 70 support early speed comparisons only. RVN Q4_K_M lost initial prefix speed on all 12 comparisons despite a median local PP gain of 3.15%. Look at prefix rates for cold workloads.

Unsloth HIP Q8 text (`733d8c8d`) allocated 242,688 and reached 231,321 including the reply. Its RTX minimum was 561 MiB against 955 on Radeon. CUDA was tighter in 23 of the 24 selected HIP Q8 layouts. A proposed OrcaRouter Q4_K_M mixed MTP plus vision extension above F16 added only 3,328 positions in the forecast, below the 4,096-position study threshold. It has no measurement.

### Qwen4 placement at fixed service levels

HIP Q8 GPU text reached 219,648 positions (`84b909d8`). For Unsloth MTP, Vulkan mixed → HIP Q8 went from 135,424 to 165,888 at 13:29. With vision, capacity instead fell from 86,016 to 78,848. Moving the projector from Radeon to CUDA and changing the split from 14:28 to 11:31 left **less** Radeon margin overall (764 → 498 MiB). Assess the entire layout.

| Unsloth MTP | Cut | CPU block IDs | Host MiB | Free RTX / RX MiB | Near PP / TG |
|---|---|---|---:|---:|---:|
| 192K Vulkan mixed · `0fcc7160` | 15:27 | 11–14, 39 | 5,292 | 932 / 799 | 320.80 / 65.67 |
| 192K HIP Q8 · `e3246a08` | 14:28 | 0–1 | 4,345 | 711 / 588 | 337.82 / 63.05 |
| 256K Vulkan mixed · `8af1b3ef` | 13:29 | 10–12, 34–39 | 7,041 | 934 / 753 | 235.91 / 55.13 |
| 256K HIP Q8 · `a291b09c` | 12:30 | 0, 12–18 | 6,931 | 811 / 1,816 | 218.55 / 49.25 |
| 256K HIP Q8 alternative · `18404e73` | 12:30 | 0, 12–16 | 6,090 | 813 / 984 | 235.95 / 49.07 |

At 192K, moving block 14 to CPU as well (`18fc663c`) left 1,010 MiB free on Radeon at 4,772 MiB host. At 256K the six-block HIP alternative saved 841 MiB against eight blocks. Near TG was close, but at 196,608 it fell from 54.33 to 47.09. Select for the occupied range that matters.

The 15 primary fixed pairs cover MTP at 192K and 256K and MTP with vision at 128K, 192K and 256K across three releases. HIP led initial local PP throughout. Vulkan led near TG in 14 of 15, including nine of ten unchanged-weight pairs and all six 256K pairs. Draft acceptance varies with the text. Across 75 points its change correlated with the TG change (Pearson r = 0.87). These related samples cannot establish causation. The alternative search also favored Vulkan for the fastest near TG in each tier and HIP for the lowest mandatory RAM. Those extrema can belong to different runs.

## Limits observed during admission

[Selected HIP screens](data/screens.json) preserve stage-specific readings. No timing curves are inferred from them.

* Inkling F16 text at 149,248 hit the load guard at 276.52 MiB Radeon free. The logged compute reservation was 491.30 MiB versus 150.05 at 32K. A single-point projection of 263.80 missed this increase. A separate bounded 32K serial DSpark check accepted 158/193 proposals. There is no full HIP Inkling curve.
* Cyber Tiel F16 MTP at 256K passed readiness with 516.86 MiB left on Radeon, then dropped below 400 during preflight. Mixed MTP completed (`24f5f119`) with just 421 MiB minimum. For F16 text at 249,036, HIP produced 338.84 / 36.19 against b13115 Vulkan 197.99 / 37.12. This is a cross-build comparison.
* Qwen4 192K F16 MTP with CPU experts cleared basic readiness at 708.83 MiB Radeon free, below the calibrated 714 MiB reserve for full work. Later Q8 qualifications apply to their own placements. Above 256K both stacks have only [initial pairs](results/preliminary.md). A supplemental activity sample gap affected nokeepai HIP 512K MTP. Required residency checks passed.
