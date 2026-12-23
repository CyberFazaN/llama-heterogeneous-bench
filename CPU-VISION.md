# CPU Vision on a text layout

[Overview](README.md) · [Measurements](data/vision.json) · [Backend comparisons](BACKENDS.md) · [Parallel and cache tests](SERVING.md) · [Offline explorer](heterogeneous-inference-showcase.html#service)

For a text-heavy agent that occasionally reads an image, a CPU projector can keep the GPU budget close to the text-only layout. On Qwen3.8 HIP the cost was about **922 MiB more peak mandatory host memory** and **roughly four seconds per cold image** just to reach computed embeddings. If images dominate, measure the full image request on the intended hardware before choosing placement. This study has no matched GPU-projector timing arm.

## Controlled text and memory comparisons

Three fresh processes used Unsloth Qwen3.8 27B UD-IQ4_XS, llama.cpp b13319, CUDA first, a 24:42 split with output pinned to Radeon, one 32,768-position slot, F16/F16 KV, no speculation, six threads, direct I/O and batch/microbatch 512/128. The two base arms disabled projector loading. The third added the BF16 companion to HIP with `--mmproj FILE --mmproj-device none`. The loader selected the CPU backend for the vision encoder and reserved CPU compute. The language model continued using both GPUs.

The timed [v1 text workload](METHOD.md#unified-context-benchmark-v1) was identical in all three processes. It had **no image seed**. The two occupied depths ended at 8,960 and 25,344 including 512 new text positions and 256 outputs. Images followed the text measurements. The earlier GPU Vision curves used a media seed and independently selected layouts.

Rates are tokens/s. GPU figures are minimum device-wide free MiB. Host figures are peak [mandatory MiB](METHOD.md#resource-accounting). Text spans the two prefix builds and two local probes. Each point has one observation. Deltas use unrounded measurements.

<!-- diagnostics -->
| Arm in run order | Local PP / TG at 8,192 | At 24,576 | Text free RTX / RX | Text host | Whole job host |
|---|---:|---:|---:|---:|---:|
| HIP | 508.25 / 21.86 | 435.35 / 20.52 | 2,717.31 / 5,888.33 | 3,266.3 | 3,266.39 |
| Vulkan | 426.54 / 22.19 | 338.76 / 20.43 | 2,717.31 / 6,169.80 | 3,110.2 | 3,110.20 |
| HIP+CPU | 505.15 / 21.83 | 433.98 / 20.47 | 2,717.31 / 5,888.34 | 4,188.1 | 4,188.40 |

| Change relative to reference | Occupied | Δ PP (tokens/s) | Δ TG (tokens/s) |
|---|---:|---:|---:|
| HIP relative to Vulkan | 8,192 | +81.70 (+19.15%) | -0.33 (-1.49%) |
| HIP relative to Vulkan | 24,576 | +96.59 (+28.51%) | +0.09 (+0.44%) |
| HIP+CPU relative to HIP | 8,192 | -3.09 (-0.61%) | -0.03 (-0.14%) |
| HIP+CPU relative to HIP | 24,576 | -1.38 (-0.32%) | -0.05 (-0.22%) |
<!-- /diagnostics -->

![Text prefill, generation, peak mandatory host memory and Radeon free memory for the three diagnostic arms.](results/cpu-vision.svg)

HIP processed the local text faster here while Vulkan left about 281 MiB more free on Radeon during text work. The initial 8,192-position cold build ran at 809.63, 706.96 and 801.47 tokens/s respectively in run order. With the CPU projector, local HIP rates were within 0.61% of bare HIP at these two depths. A single run per arm cannot resolve small differences reliably.

### Where memory went

* Both HIP logs reported the same target reservations in MiB, RTX / RX. Model buffers were 4,090.79 / 8,730.99, KV 768 / 1,280, recurrent state 56.11 / 93.52 and compute 43.51 / 41.05. KV therefore cost 64 KiB per allocated position across both GPUs.
* HIP ready minima were 2,729.31 / 5,917.18 MiB bare and 2,729.31 / 5,917.20 with CPU Vision. All-work minima rounded to 2,715.31 / 5,888.33 in both. The active Radeon residency gap was zero in all three arms. No measurable additional GPU reservation appeared for the CPU tower. This does not quantify savings against a GPU tower.
* The BF16 file was 931,146,432 bytes. CPU model and compute buffers were 887.99 and 248.10 MiB. Mandatory host peak rose by 921.8 MiB over the common text phases and 922.01 MiB over the whole job. Peak reclaimable memory rose from 2.04 to 883.21 MiB. File size, reservations and these separate peaks cannot be added to predict RAM demand.
* During the two cold image phases, free minima were 2,715.31 / 5,888.33 MiB and mandatory host peaked at 3,538.7 MiB. The native model-loaded timestamp moved from 5.203 s on bare HIP to 5.555 s with the projector. That clock precedes the ready hold and measures more than projector loading.

## What the image clock measures

The 768 × 512 fixtures reverse the colors of the two rectangles. Both uncached Qwen3.8 requests returned the expected right-hand color, followed by a clean PONG reset. The encoder produced 384 embeddings per image. The loader warned about a 1,024-token minimum for grounding. Simple color checks cannot validate grounding.

| Qwen3.8 HIP | Dispatch to embeddings | Native prompt | Native generation | Whole request |
|---|---:|---:|---:|---:|
| Blue | 3,953.46 ms | 4,919.87 ms | 46.24 ms | 4,972.85 ms |
| Red | 3,986.14 ms | 4,746.70 ms | 46.48 ms | 4,799.32 ms |

The encoder interval runs from native batch dispatch to the output embedding trace, before final copy and decoder work. It includes dispatch overhead and excludes earlier preprocessing. The native prompt clock spans the image path and language-model work on 413 positions. **These intervals overlap.** Subtracting encoder time from prompt time would still include overhead. Isolated LLM prefill for the image requests is unknown. The whole request includes generation and client overhead. The local text PP table above excludes image processing entirely.

## Compatibility checks at 32K

Two additional serving processes combined CPU Vision with speculation and two slots. Each used its own target, tower, cache policy and schedule. Both passed cold blue, red and reset checks, and overlapping ticket requests returned the two distinct expected values. Ticket overlap measures simultaneous client requests. The image requests were separate.

| Configuration | Effective slots | CPU tower model / compute MiB | Accepted / proposed | Ticket overlap |
|---|---|---:|---:|---:|
| Qwen4 nokeepai IQ4_XS · HIP MTP · 13:29 · Q8/Q8 | Unified 2 sharing 32,768 | 585.72 / 248.10 | 50 / 91 | 1.40 s |
| Inkling Unsloth UD-IQ4_XS · Vulkan DSpark · 6:43 · F16/F16 | Fixed 2 × 16,384 | 612.05 / 114.80 | 147 / 235 | 5.17 s |

* Qwen4 used an alternate Q8_0 projector with mixed F16/Q8_0 tensors and a target revision warning. With idle caching enabled and a 16,384 MiB ceiling, A → B → A logged a 30.86 ms restore. The return reused 931 positions and evaluated four. It generated a different continuation.
* Inkling used BF16, serial placement and an external drafter with RAM caching off. Both processes initialized two draft sequences. The acceptance totals include **all** smoke requests. Qwen4 accepted zero drafts on the two short image replies.

| Cold requests, blue / red | Embeddings per image | Encode interval ms | Whole request ms | Generated tokens |
|---|---:|---:|---:|---:|
| Qwen4 MTP | 384 | 3,670 / 3,531 | 4,607 / 4,143 | 2 / 2 |
| Inkling DSpark | 260 | 1,819 / 1,851 | 4,171 / 3,553 | 39 / 37 |

These are implementation checks. Different architectures, projectors, image token counts and completion lengths preclude a controlled comparison. No test establishes maximum-context fit, other architectures, DFlash2 support, sustained traffic or a visual quality ranking.
