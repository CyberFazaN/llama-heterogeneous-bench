# Engineering findings and configuration trade-offs

[Overview](README.md) · [HIP and Vulkan comparisons](BACKENDS.md) · [Protocol](METHOD.md) · [Checkpoint CSV](data/checkpoints.csv)

Start with required context including the reply. Choose text or vision, then decide whether long prefill or interactive generation dominates. Try a complete GPU layout first. A small reduction in weight size can save far more CPU work than a change to cache precision. Check quality on your own tasks before trading weight precision for speed.

## Evidence map

The [interactive explorer](heterogeneous-inference-showcase.html) and family tables include full research controls and alternative placements. The three backend columns count completed full curves, including diagnostics. Maxima use only the [capacity selection](METHOD.md#evidence-classes). Features and weights differ between columns.

| Family | Vulkan b13115 | Vulkan b13319 | HIP b13319 | Largest GPU allocation | Largest with CPU experts |
|---|---:|---:|---:|---:|---:|
| [Qwen3.8 27B](results/qwen3.8-27b.md) | 58 | 1 | 96 | 242,688 | — |
| [Inkling 2 Mini](results/inkling-2-mini.md) | 38 | — | — | 210,688 | — |
| [Qwen4 35B-A3B](results/qwen4.md) | 136 | 1 | 64 | 219,648 | 262,144 |
| [Cyber Tiel Coder](results/cyber-tiel-35b-a3b.md) | 39 | — | 5 | 262,144 | 262,144 |

For service decisions, see [parallel jobs and single-slot RAM caching](SERVING.md) and [CPU-hosted vision projectors](CPU-VISION.md). Those b13319 workloads have separate evidence and do not enter this table.

The examples below use **b13115 Vulkan** unless marked otherwise. See the [backend study](BACKENDS.md) for controlled b13319 comparisons, optimized HIP placements and limits on reusing these layouts.

## When does speculation pay?

These [independent b13115 controls](data/controls.json) held Qwen4 Unsloth UD-IQ4_XS, 32K allocation, 13:29 cut, F16 KV and text input fixed. At 24,576 occupied positions, we measured the following rates in tokens/s.

| Method | Local PP | TG | Accepted / proposed drafts |
|---|---:|---:|---:|
| Off | 729.88 | 60.54 | — |
| Embedded MTP, up to 2 | 672.57 | 93.53 | 166 / 176 |
| External Q8_0 DFlash2 on Radeon, up to 7 | 705.33 | 45.03 | 130 / 860 |

MTP gave the fastest generation here. DFlash2 executed and accepted drafts but fell behind ordinary decoding. A working drafter can cost more to run and verify than it saves. The Q8_0 in this row describes draft weights. Both KV caches used F16. Draft acceptance is workload dependent.

## How much does mixed KV buy?

![GPU text allocations for four weight files with F16 keys. Q8_0 values allow larger qualified contexts in all four examples.](results/capacity.svg)

These are selected full allocations. Inkling and Qwen4 keep the same cuts across the two bars. Qwen3.8 changes from 23:43 to 21:45 and Cyber Tiel from 13:29 to 12:30. Exact capacity depends on both placement and cache.

A second [control series](data/controls.json) held the same target and cut at 98,304 positions, with speculation off. Rates are tokens/s. KV is the sum of logged GPU cache allocations.

| Key / value | KV MiB | PP / TG at 73,728 | PP / TG at 90,439 |
|---|---:|---:|---:|
| F16 / F16 | 2,400 | 678.18 / 54.37 | 696.93 / 52.85 |
| F16 / Q8_0 | 1,950 | 635.40 / 49.26 | 657.66 / 47.82 |
| Q8_0 / Q8_0 diagnostic | 1,275 | 636.20 / 54.91 | 637.28 / 53.26 |

Mixed KV saved 450 MiB and gave up throughput here. Unsloth GPU text layouts at 12:30 reached 139,520 with F16 (`4220cabd`) and 169,984 with mixed KV (`9a450aab`). On this architecture the attention index also follows key precision.

Symmetric Q8 completed its control. Radeon free memory during prefix building fell from 2,588.97 MiB at 8,192 to 2,507.46 at 49,152, a drop of 81.51 MiB. That exceeded the 50 MiB diagnostic threshold for this interval. Depth-dependent workspace can erode apparent cache savings. We excluded this path from the capacity recommendations. This result applies to the tested attention path.

## Qwen4 · choose between prefill, decode and margin

[Full Qwen4 table](results/qwen4.md) · [Unsloth](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) · [SC117](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF) · [nokeepai](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF)

All three IQ4_XS releases use 40 body blocks, NextN and output, giving 42 split units. The standard lazy IQ4_NL embedding shard is separate from target weight precision. Full runs use the original table without optional adapters. The routed tensors per body block occupy 416 MiB for Unsloth and SC117 and 408 MiB for nokeepai.

* **256K Unsloth MTP.** F16 (`71710a6e`, 19:23, 11 CPU blocks) delivered 287.90 PP / 43.01 TG at 196,608. Mixed (`8af1b3ef`, 13:29, nine blocks) delivered 256.93 / 55.50 and reduced mandatory RAM from about 7,874 to 7,041 MiB. Draft acceptance at that point was 57% versus 91%. Placement and acceptance changed along with KV, so this is a choice between complete layouts.
* **128K Unsloth vision.** With the BF16 projector on Radeon and MTP off, moving block 12 to CPU (`5f311eb1`) left 512/432 MiB free and gave 537.78 / 47.23 at 123,207. Moving blocks 0–2 with a different cut (`de82130f`) left 876/981 MiB and gave 467.72 / 46.09. The latter is a practical choice for more GPU margin. For MTP plus vision, `b282b812` uses CUDA projection and CPU blocks 10–12 and 38.

**SC117 measurements remain specific to SC117.** Even when the layout overlaps, use the result for the actual weight file. Their first-shard headers can match while full digests differ.

[Initial probes](results/preliminary.md) on Vulkan cover 24 configurations each at 320K, 384K and 448K and 21 at 512K. The three 512K F16 MTP plus vision combinations remained forecasts. HIP adds 24 separate Q8/Q8 initial probes across those four allocations. A 1,048,576-position metadata limit says nothing about tested depth.

## Cyber Tiel · which expert blocks matter?

[Full Cyber Tiel table](results/cyber-tiel-35b-a3b.md) · [Publisher GGUFs](https://huggingface.co/peculiar-ragdoll/Cyber-Tiel-Coder-35B-A3B-GGUF)

UD-IQ4_XS fits native 256K text, MTP or vision separately without CPU experts. Combining the one-proposal MTP head with BF16 vision changes the budget. F16 with CUDA projection reached 213,248 (`10c65ffe`), mixed with Radeon projection reached 259,840 (`23e32438`), and F16 with four CPU blocks and CUDA projection reached 262,144 (`3ce446f4`). If the last 2,304 positions are dispensable, mixed avoids offload.

For UD-Q4_K_XL, GPU text reached 83,456 F16 and 99,584 mixed. GPU MTP reached 74,240 and 92,160 respectively. GPU BF16 vision plus MTP lacked a layout clearing the planning reserve. CPU placements qualified all four modes at 128K, 192K and 256K with both KV pairs. A planning shortfall provides no evidence of feature incompatibility.

* At 128K F16 MTP a 13:29 [allocation screen](data/controls.json) with blocks 12, 38 and 39 on CPU left just 497.56 MiB on CUDA and failed the 512 MiB ready requirement. The selected four-block full (`acd442d2`) gave 290.65 PP / 64.86 TG at 98,304. This rejection concerns one placement only.
* At 256K MTP, F16 with ten blocks (`14561240`) used 7,955.66 MiB mandatory and gave 146.35 / 39.99 at 196,608. Mixed with eight (`0e8c00a9`) used 6,922.20 MiB and gave 136.60 / 38.45. Here the host saving costs throughput on both measures.

## Dense and looped architectures

[Qwen3.8-27B](results/qwen3.8-27b.md) combines 48 recurrent Gated DeltaNet layers and 16 full-attention layers. Recurrent state and the growing attention cache need separate budgets. The 66 units include NextN and output. The 48 primary Vulkan layouts use GPU layers across Unsloth, RVN and OrcaRouter IQ4_XS and Q4_K_M variants. Use the release-specific projector. MTP proposes up to two tokens. Unsloth IQ4_XS text reached 156,160 F16 (`f229816d`) or 191,744 mixed (`3dc6d4fa`). At the common 8,192 point these gave 419.69 / 22.21 and 417.17 / 22.55. The F16 MTP layout (`bea8439d`) gave 399.64 / 43.45 there but allocated 131,584.

[Inkling 2 Mini](results/inkling-2-mini.md) repeats physical blocks 6–17 three times. Its 24 physical blocks yield 48 logical visits plus output. All 38 profiles keep logical 6–41 together on Radeon at 6:43. Splitting the repeated region multiplies cross-device boundaries, a costly pattern in [earlier trials](archive/heterogeneous-inference/README.md). Conventional CPU expert placement was outside this looped design.

AtomicChat and Unsloth use matched external Q8_0 DSpark drafters on Radeon with up to two proposals and CUDA vision projectors. Check the pipeline flag for each layout. AtomicChat AD-IQ4_XS mixed text reached 210,688 (`cebf1d68`), while mixed DSpark reached 168,960 (`171d33f2`). At 8,192 TG rose from 45.90 to 56.19. Unbound has text and vision with BF16 or Q8_0 projectors. OrcaRouter Mix-16G has text coverage only.

## What carried over from the archive?

The [archived transfer test](archive/heterogeneous-inference/docs/hardware.md) measured median host-staged CUDA to Radeon copies of 54.8 μs at 20 KiB and 2.825 ms at 5 MiB. This motivates contiguous ownership, especially for repeatedly visited blocks. Those copy timings cannot be subtracted from current server timings to infer a Thunderbolt penalty.

In [b12933](archive/heterogeneous-inference/README.md), Cyber Tiel IQ4_XS 256K with symmetric Q8 saw MTP improve initial TG from 74.6 to 93.3 but fall behind near the end (31.8 versus 35.2). The current F16 pair (`c4dfa074` and `93462aa2`) retains a near-depth advantage. Cache, placement and runtime changed, preventing attribution to a build alone. The older b13013 and b13058 follow-ups include Qwen4 IQ4_NL targets and different host accounting. Keep those curves separate even where occupied depths match.
