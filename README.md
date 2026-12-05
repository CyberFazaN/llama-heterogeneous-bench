# Heterogeneous GPU inference with llama.cpp

Can a laptop GPU and an external GPU from a different vendor run a model that fits on neither card alone? This independent, ongoing research project uses llama.cpp to run local language models across an **8 GB NVIDIA RTX 4060 Laptop GPU** and a **16 GB AMD Radeon RX 6900 XT** connected over Thunderbolt 4. We measure how fast the models ingest prompts and generate tokens as the context fills, how much memory each GPU needs, and when features such as speculative decoding are worth their memory cost.

The published dataset covers **191 configurations** and **907 paired prompt-processing and generation measurements** across **14 model variants and quantizations**, with context allocations from **32K to 256K**. The curves help answer practical questions: How large a context can I reserve? How much does a long conversation slow down the next turn? Can a different quantization, cache precision, or GPU placement make room for a larger model or an image projector?

## Test system

| Component | Setup |
| --- | --- |
| Internal GPU | NVIDIA GeForce RTX 4060 Laptop GPU, 8 GB GDDR6, CUDA |
| External GPU | AMD Radeon RX 6900 XT, 16 GB GDDR6, Vulkan via RADV, connected over Thunderbolt 4 |
| Host | Intel Core i9-13900H, 46.67 GiB OS-visible RAM, Arch Linux |
| Inference engine | Upstream llama.cpp b12933, commit `51b2562cd` |

Most configurations distribute model layers and their computation across the two GPUs. Each GPU has its own VRAM budget, so a placement can run short of memory on one card while the other still has room. Two configurations use the Radeon alone. Selected Cyber Tiel configurations deliberately place some routed expert weights in system RAM and compute those experts on the CPU. [Full environment and backend details](docs/hardware.md)

## What runs, and how fast?

The study covers **Qwen3.8 27B**, **Inkling 2 Mini**, and **Cyber Tiel Coder 35B-A3B**. It tests different GGUF weight quantizations and key/value (KV) cache precisions, as well as text, single-image vision, and speculative decoding. The Qwen and Cyber Tiel configurations use embedded multi-token prediction (MTP) where enabled. Selected Inkling configurations use a separate DSpark draft model.

**PP** is local prompt processing and **TG** is token generation. Both rates are in **tokens per second**. Initial is measured at **8,192 occupied positions** for every row. Near reports the actual occupied depth before the final probe. A 32K allocation reserves 32,768 positions.

| Model and weight quantization | Allocated | KV | Workload | Speculation | Initial PP / TG | Near occupied | Near PP / TG |
| --- | ---: | --- | --- | --- | ---: | ---: | ---: |
| [Qwen RVN Q4_K_M](data/v1/results/qwen-rvn.md) `217dffdf6dad` | 32K | F16 | Vision | Off | 382.6 / 19.4 | 27,852 | 255.9 / 18.1 |
| [Qwen RVN Q4_K_M](data/v1/results/qwen-rvn.md) `2c7eed7f9ee6` | 32K | F16 | Vision | MTP | 366.1 / 39.4 | 27,852 | 238.9 / 35.9 |
| [Inkling AtomicChat AD-Q4_K](data/v1/results/inkling-atomicchat.md) `2f22cf020630` | 64K | F16 | Vision | Off | 400.9 / 41.9 | 58,982 | 273.1 / 35.8 |
| [Inkling AtomicChat AD-Q4_K](data/v1/results/inkling-atomicchat.md) `86f92404b3e9` | 64K | F16 | Vision | DSpark | 392.3 / 63.9 | 58,982 | 264.0 / 57.8 |
| [Inkling AtomicChat AD-Q4_K](data/v1/results/inkling-atomicchat.md) `4151bdc88302` | 128K | Q8_0 | Vision | DSpark | 368.2 / 51.6 | 123,207 | 183.8 / 45.3 |
| [Inkling OrcaRouter Mix-16G](data/v1/results/inkling-orcarouter.md) `603595e7c95e` | 32K | F16 | Text, Radeon only | Off | 349.9 / 53.5 | 27,852 | 318.6 / 50.0 |
| [Cyber Tiel UD-IQ4_XS](data/v1/results/cyber-tiel-iq4-xs.md) `eaaa7fac82e6` | 256K | Q8_0 | Text | Off | 791.6 / 74.6 | 249,036 | 176.0 / 35.2 |
| [Cyber Tiel UD-IQ4_XS](data/v1/results/cyber-tiel-iq4-xs.md) `b0d3c4d872a6` | 256K | Q8_0 | Text | MTP | 744.8 / 93.3 | 249,036 | 148.9 / 31.8 |
| [Cyber Tiel UD-IQ4_XS](data/v1/results/cyber-tiel-iq4-xs.md) `97281458bedb` | 256K | Q8_0 | Vision | Off | 792.4 / 76.0 | 249,036 | 176.7 / 35.3 |
| [Cyber Tiel UD-Q4_K_XL](data/v1/results/cyber-tiel-q4-k-xl.md) `5802c29580ff` | 256K | Q8_0 | Text, CPU experts | Off | 372.6 / 57.8 | 249,036 | 136.3 / 30.4 |

Each ID suffix identifies the exact row on the linked model page. KV precision applies to both keys and values in these examples. Vision rows measure new text processing and generation with an image already in the context. See the [complete configuration index](data/v1/results/README.md) and [full curves](data/v1/checkpoints.csv) for intermediate depths, runtime settings, and memory measurements.

## What the curves tell us

- **Context occupancy matters more for speed than the configured slot size in these tests.** Across all 191 configurations, median local PP fell **51.5%** and median TG fell **20.2%** from Initial to Near. In 80 compatible comparisons at the same 8,192 occupied positions, reserving a larger slot changed median PP by **−0.15%** and TG by **−0.06%**. The larger slots still reduced the minimum free VRAM observed during the full run by a median **348 MiB on CUDA** and **979 MiB on Radeon**. A larger slot mainly cost memory at the shared starting depth. Filling that slot was where speed fell.
- **The payoff from speculation depends on the model and depth.** Across 17 matched dense Qwen comparisons, MTP raised median Near TG by **76.8%**. Across eight Cyber Tiel IQ4_XS comparisons, its median advantage went from **+15.4% at Initial** to **−5.9% at Near**. Seven matched Inkling DSpark comparisons gained **39.6% median Near TG**, even though two started slower and pulled ahead at the next measured depth. A short-context speedup can give the wrong answer for a long session.
- **Placement determines which configurations have enough headroom.** Cyber Tiel IQ4_XS reached **249,036 occupied positions** in both text and vision without CPU expert offload, at about **176 local PP / 35 TG** with speculation off. The larger Q4_K_XL example uses CPU expert offload at the same depth. On Inkling AtomicChat, moving the 128K vision configuration’s DSpark drafter from Radeon to CUDA recovered about **791 MiB** of minimum Radeon headroom, with **15.5–18.2%** lower TG at four shared depths. Measure each device separately when choosing where to put draft or projector weights.

![Measured local prompt processing and generation versus occupied context for three configurations](figures/example-curves.svg)

Markers show measured points. Lines connect checkpoints as a reading aid. The three curves illustrate different workloads and model behavior across depth. [Comparative analysis](docs/analysis.md) · [Placement case studies](legacy/remediation/README.md)

## How performance is measured

**Allocated capacity** is the number of positions the server reserves for a context. **Occupied depth** is how much that slot already holds, including image positions in vision runs. A single throughput number hides what happens between an almost empty slot and a long conversation.

Each curve starts at **8,192 occupied positions**, then measures **25%, 50%, and 75%** of allocated capacity where distinct. The 25% checkpoint coincides with Initial at 32K. The final **Near** checkpoint depends on slot size and leaves enough room for the probe, generation, and a safety reserve. The server builds context incrementally in one slot, extends a common prefix, and verifies how much of that prefix it reuses.

| Metric | What it measures |
| --- | --- |
| Local PP | How quickly the server processes 512 new text positions after reusing the occupied prefix. |
| TG | How quickly the server generates the subsequent 256 tokens in the same request. |
| Cumulative incremental PP | The rate for all committed prompt work used to build the context up to that point. It combines new positions and their measured processing time, excluding generation, cache repair, and cooldowns. |
| Cold prefill PP | The prompt-processing rate from an empty slot. The standardized text runs record this for the first 8,192 positions. Vision runs report their mixed image seed separately. |

Hardware telemetry records device activity, temperatures, power, and memory. Validation checks include per-GPU free VRAM, Radeon memory residency, process swap, and completion of the configured workload. [Detailed methodology](docs/methodology.md) · [Telemetry fields and archive](data/v1/README.md#telemetry)

## Explore and reproduce

- Browse the [configuration index](data/v1/results/README.md) by model and quantization for per-depth rates and configuration IDs.
- Download [checkpoint measurements](data/v1/checkpoints.csv), [effective server arguments and metadata](data/v1/metadata.json), or the [compressed raw telemetry](data/v1/telemetry.tar.gz). The [data dictionary](data/v1/README.md) explains how to join the files.
- Follow the [reproduction guide](docs/reproduce.md) for model sources, the pinned engine, workload replay, and table and figure generation from the public data.
- Read the [historical archive](legacy/README.md) for earlier cold-prefill tests, backend investigations, and engine comparisons under their original measurement methods.

These results describe one hardware setup, one pinned engine, and the tested workloads. Complete curves show operation at the measured depths with the configured reserve. Stability at a completely full slot, throughput on other hardware, and model quality fall outside the study. Short telemetry phases can have sparse sensor readings. [Interpretation and limitations](docs/analysis.md)
