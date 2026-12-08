# Historical heterogeneous GPU inference studies

The earlier measurement campaigns below preserve their original engine revisions, workloads and scopes. See the [Unified Context Benchmark v1 overview](../README.md) for current performance curves. Historical cold PP and cached TG use different procedures from v1 local PP and paired TG.

Can a laptop GPU and a Thunderbolt eGPU serve models that exceed either card’s VRAM? On this Linux setup, CUDA and RADV layer splitting served six GGUFs at up to 128K allocated positions. The best split depended on model architecture, and the fastest cold-prompt configuration sometimes decoded more slowly.

## Test environment

| Component | Tested configuration |
| --- | --- |
| Laptop GPU | NVIDIA GeForce RTX 4060 Laptop GPU, Ada AD107M, 8 GB GDDR6, CUDA, NVIDIA 620.73.04 |
| External GPU | AMD Radeon RX 6900 XT, RDNA 2 Navi 21 / gfx1030, 16 GB GDDR6, RADV Vulkan, Mesa 26.3.1-arch1.3, `rebar: 0` |
| Connection | Thunderbolt 4 host, negotiated 40 Gb/s raw per direction |
| Host | Intel Core i9-13900H, 6 P-cores + 8 E-cores, 20 threads, approximately 46 GiB OS-visible RAM |
| Software | Arch Linux, kernel 7.3.6-arch1-1, CUDA Toolkit 13.5.0, GNU 16.2.1 |
| llama.cpp | Primary build [b12881](https://github.com/ggml-org/llama.cpp/commit/779b413a673d8c05b3be7c7108bf5d5e45841f9b) (`779b413a673d8c05b3be7c7108bf5d5e45841f9b`). Historical feature matrix [b12866](https://github.com/ggml-org/llama.cpp/commit/81a22ceb7bf3026860664cc08d8918849c7ad65d) (`81a22ceb7bf3026860664cc08d8918849c7ad65d`). |

[Hardware and backend notes](docs/hardware-and-backends.md) include vendor specifications, measured transfer rates and residency checks.

## Models

| Target | GGUF quantization | Options tested |
| --- | --- | --- |
| Qwen3.8 27B Unsloth | UD-Q4_K_M | Embedded MTP, BF16 vision projector |
| Qwen3.8 27B RVN | Q4_K_M multilingual MTP | Embedded MTP, Q8_0 vision projector |
| Qwen3.8 27B OrcaRouter | Q4_K_M | Embedded MTP, F16 vision projector |
| Inkling 2 Mini Unsloth | UD-Q4_K_M mixed | BF16 vision projector, Q8_0 DSpark sidecar |
| Inkling 2 Mini AtomicChat | AD-Q4_K mixed | BF16 vision projector, Q8_0 DSpark sidecar |
| Inkling 2 Mini OrcaRouter | Mix-16G, 4.82 bpw | Text |

Quantization names describe mixed tensor recipes. The model reports link to publishers and list the exact files.

## Populated 32K text

Single-slot b12881, F16 K/V, Flash Attention, speculation and vision disabled. PP is evaluated prompt tokens per second. TG is evaluated output tokens per second, including any reasoning. TTFT is wall time to first visible content. The Qwen analysis and Inkling recall workloads are separate cohorts. Use each row to size a configuration and compare rates only within matched workload pairs.

| Model | CUDA:Radeon | Batch / microbatch | Prompt positions | PP | TG | TTFT (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen Unsloth | 36:64 | 512/256 | 26,214 | 528.79 | 18.20 | 49.58 |
| Qwen RVN | 36:64 | 512/256 | 26,214 | 580.05 | 17.69 | 45.20 |
| Qwen OrcaRouter | 36:64 | 512/256 | 26,214 | 575.67 | 17.80 | 45.54 |
| Inkling Unsloth | 6:43 | 1024/256 | 26,203 | 565.15 | 41.67 | 49.76 |
| Inkling AtomicChat | 6:43 | 1024/256 | 26,203 | 585.68 | 43.09 | 48.01 |
| Inkling OrcaRouter | 6:43 | 1024/256 | 26,203 | 572.45 | 41.47 | 47.95 |

The primary rows used GPU-resident inference layers and KV, with the expected host-mapped token embeddings. Sampled counters found no spill in these selected runs. Headroom depends on other GPU workloads.

## Context and feature envelope

K denotes 1,024 positions. Long-context tests generally filled about 80% of the slot. Vision used a single image and the matching projector on CUDA.

| Capacity | K/V | Qwen variants | Inkling Unsloth / AtomicChat | Inkling OrcaRouter |
| --- | --- | --- | --- | --- |
| 32K | F16 | Text, MTP, vision, MTP + vision | Text or vision, both with optional DSpark | Text |
| 64K | F16 | Text, MTP, vision, MTP + vision | Text or vision, DSpark for vision | Text |
| 96K | Q8_0 | Text, MTP, vision, MTP + vision | Text or vision, DSpark for vision | Text |
| 128K | Q8_0 | Text, MTP or vision | Text or vision, DSpark for AtomicChat vision only | Text |

Inkling DSpark uses the matched Q8_0 sidecar on Radeon at depth 2 for Unsloth or depth 3 for AtomicChat. The table summarizes the [75 validated upstream profiles](benchmarks/README.md).

At 96K Q8_0, Qwen RVN at 30:70 measured 249.69 PP on cold text and 15.59 TG on its cached continuation. Enabling MTP and vision changed that to 221.32 PP and 29.08 TG on the one-image fixture. At 128K Q8_0, plain text measured **224–233 PP / 14.6–15.0 TG** across Qwen variants (cold PP and cached-continuation TG) and **316–391 PP / 33.1–34.4 TG** across Inkling variants, using the per-model settings and approximately 105K occupied positions. [Qwen samples](benchmarks/qwen/serving-samples.csv) · [Inkling samples](benchmarks/inkling/serving-samples.csv)

## Configuration choices

- **Qwen cold text:** Start at 36:64 for 32K F16. Against 30:70, Unsloth’s median cold TTFT improved 8.6% over three runs per split. RVN and OrcaRouter each improved approximately 9% in single matched pairs. Loaded decode fell slightly. Use the distinct feature layouts for MTP and vision.
- **Qwen generation:** At 32K F16 and 30:70, embedded MTP raised loaded decode from about 18 to 42–44 tok/s on selected text fixtures at the cost of slower prefill and extra Radeon allocations. It is most promising for longer outputs or reused prefixes. Output changes on a code fixture limit the quality claim.
- **Inkling:** Use CUDA-first 6:43 to keep repeated weights and their per-visit state on Radeon. Raising batch/microbatch together to 1024/256 cut 32K text cold TTFT by 11–13 s. On OrcaRouter alone, Radeon-only 32K Q8_0 achieved 51.73 TG versus 43.64 on the matched mixed Q8_0 control, with less free VRAM and slightly slower cold TTFT.
- **Inkling DSpark:** The populated 32K text tests cut cached wall time from 2.96 to 2.51 s for Unsloth and 6.55 to 4.24 s for AtomicChat. Drafts added about 1 GiB on Radeon and slightly slowed both cold turns. Use draft off for cold latency and the qualified rows for decode-heavy or cached turns. [DSpark results and settings](docs/inkling.md#dspark-compatibility-and-settings)
- **Thunderbolt and allocation:** The tested mixed backend staged copies through host memory. CUDA → Radeon took about 55 µs for 20 KiB and 2.83 ms for 5 MiB. Keep GPU boundaries few and verify model, KV, compute and projector allocations. An offload count alone missed multi-GiB host fallback on an older Inkling build.
- **Optimization:** The measured runtime layout and batching changes provided the practical gains. The tested Vulkan norm, matvec, routing and attention changes showed no material end-to-end benefit.

## Engine choice

Upstream b12881 remains the preferred engine for this hardware and model set. The Unsloth mix showed no material gain on populated Qwen 32K text. On AtomicChat 32K DSpark it decoded 10.6% faster and used about 360 MiB less peak Radeon VRAM, while cold wall time increased 6.5%. The same mix fell back to host weights on the scaled-expert Inkling Unsloth target.

InkWeave completed the short Qwen image pilot faster and ran Qwen 96K text without the Radeon residency gaps seen in the paired upstream controls. Its 96K cold turns were 6.7–7.7% slower, while cached MTP was faster. The tested InkWeave build rejected the three Inkling targets at load. These are revision-, workload- and hardware-specific results. [Matched engine comparisons](docs/engine-comparison.md)

## Reproduce and inspect the data

- [Build, launch commands and benchmark methodology](docs/methodology.md)
- [Hardware, transfers and backend behavior](docs/hardware-and-backends.md)
- [Qwen model and context findings](docs/qwen.md) · [Qwen profiles](benchmarks/qwen/profiles.csv)
- [Inkling placement and drafting findings](docs/inkling.md) · [Inkling profiles](benchmarks/inkling/profiles.csv)
- [Runtime and source optimization findings](docs/optimization-findings.md)
- [Benchmark data and column definitions](benchmarks/README.md)

Original text and measurement data are available under [CC BY 4.0](../../../LICENSE).

## Unified v1 remediation history

[The seven original Radeon headroom cases](remediation/README.md) preserve partial measurements, superseded placements and the final-run mapping. Current v1 performance remains in the finalized dataset.
