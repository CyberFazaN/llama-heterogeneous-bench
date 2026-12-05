# Heterogeneous LLM Inference Benchmarks — NVIDIA + AMD

This independent research project measures local LLM inference with llama.cpp using NVIDIA CUDA and AMD Vulkan/RADV GPUs together. It investigates how mixed-vendor acceleration behaves as prompts get longer, and how weight quantization, key/value (KV) cache precision, speculative decoding, and hardware placement affect throughput and memory headroom.

**24 GB physical VRAM across two independent GPUs** · **Up to 256K context allocation**

**191 validated configurations** · **907 paired performance measurements**

The results cover 14 published model and quantization combinations across Qwen3.8-27B, Inkling 2 Mini, and Cyber Tiel Coder 35B-A3B. The curves show what fits on this hardware, how inference speed changes as the slot fills, and when faster generation costs more memory or slows prompt processing.

![Local prompt processing and token generation versus occupied depth for three 64K F16 text configurations](figures/example-curves.svg)

The chart uses the first three configurations in the table below. All three use a 64K allocation, F16 KV, and text input with speculation off and no CPU expert offload. Architecture, exact weight quantization, and GPU placement vary across the models. Markers show measured checkpoints through 58,982 occupied positions. Lines guide the eye between measurements.

## Test system

| Component | Setup |
| --- | --- |
| Internal GPU | NVIDIA GeForce RTX 4060 Laptop GPU, 8 GB GDDR6, CUDA |
| External GPU | AMD Radeon RX 6900 XT, 16 GB GDDR6, Vulkan via RADV, connected over Thunderbolt 4 |
| Host | Intel Core i9-13900H, 46.67 GiB OS-visible RAM, Arch Linux |
| Inference engine | Upstream llama.cpp b12933, commit `51b2562cd` |

Most configurations distribute model layers and their computation across the two GPUs. Each GPU has its own VRAM budget, so a placement can run short of memory on one card while the other still has room. Two configurations use the Radeon alone. Selected Cyber Tiel configurations deliberately place some routed expert weights in system RAM and compute those experts on the CPU. [Full environment and backend details](docs/hardware.md)

## Representative benchmark results

The first rows use standard Unsloth GGUF distributions and the peculiar-ragdoll Cyber Tiel Coder MTP-enabled weight distribution with speculation disabled at runtime. Further rows show what changes with MTP, DSpark, vision, longer allocations, or CPU expert placement.

**PP** is local prompt processing and **TG** is token generation. Both rates are in **tokens per second**. Initial is measured at **8,192 occupied positions** for every row. Near reports the actual occupied depth before the final probe. A 32K allocation reserves 32,768 positions.

| Model · distribution or variant | Weight quant. | Allocated | KV | Workload | Speculation | Initial PP / TG | Near occupied | Near PP / TG |
| --- | --- | ---: | --- | --- | --- | ---: | ---: | ---: |
| [Qwen3.8-27B · Unsloth](data/v1/results/qwen-unsloth.md#qwen-unsloth-363d268fba1e) | UD-Q4_K_M | 64K | F16 | Text | Off | 365.2 / 20.1 | 58,982 | 161.1 / 17.0 |
| [Inkling 2 Mini · Unsloth](data/v1/results/inkling-unsloth.md#inkling-unsloth-65e5fe0c28c7) | UD-Q4_K_M | 64K | F16 | Text | Off | 376.4 / 41.7 | 58,982 | 262.6 / 34.4 |
| [Cyber Tiel Coder 35B-A3B · peculiar-ragdoll](data/v1/results/cyber-tiel-q4-k-xl.md#cyber-tiel-q4-k-xl-578b6d7ed9e2) | UD-Q4_K_XL | 64K | F16 | Text | Off | 828.7 / 76.6 | 58,982 | 485.6 / 61.7 |
| [Qwen3.8-27B · Unsloth](data/v1/results/qwen-unsloth.md#qwen-unsloth-6aadce3fdebc) | UD-Q4_K_M | 64K | F16 | Text | MTP | 344.1 / 38.9 | 58,982 | 148.8 / 27.9 |
| [Inkling 2 Mini · Unsloth](data/v1/results/inkling-unsloth.md#inkling-unsloth-6b61f3cbc049) | UD-Q4_K_M | 32K | F16 | Vision | Off | 373.8 / 41.7 | 27,852 | 337.5 / 38.8 |
| [Inkling 2 Mini · Unsloth](data/v1/results/inkling-unsloth.md#inkling-unsloth-9717ee611f36) | UD-Q4_K_M | 32K | F16 | Vision | DSpark | 374.3 / 43.0 | 27,852 | 326.3 / 56.0 |
| [Inkling 2 Mini · AtomicChat](data/v1/results/inkling-atomicchat.md#inkling-atomicchat-4151bdc88302) | AD-Q4_K | 128K | Q8_0 | Vision | DSpark | 368.2 / 51.6 | 123,207 | 183.8 / 45.3 |
| [Cyber Tiel Coder 35B-A3B · peculiar-ragdoll](data/v1/results/cyber-tiel-iq4-xs.md#cyber-tiel-iq4-xs-eaaa7fac82e6) | UD-IQ4_XS | 256K | Q8_0 | Text | Off | 791.6 / 74.6 | 249,036 | 176.0 / 35.2 |
| [Cyber Tiel Coder 35B-A3B · peculiar-ragdoll](data/v1/results/cyber-tiel-iq4-xs.md#cyber-tiel-iq4-xs-b0d3c4d872a6) | UD-IQ4_XS | 256K | Q8_0 | Text | MTP | 744.8 / 93.3 | 249,036 | 148.9 / 31.8 |
| [Cyber Tiel Coder 35B-A3B · peculiar-ragdoll](data/v1/results/cyber-tiel-iq4-xs.md#cyber-tiel-iq4-xs-97281458bedb) | UD-IQ4_XS | 256K | Q8_0 | Vision | Off | 792.4 / 76.0 | 249,036 | 176.7 / 35.3 |
| [Cyber Tiel Coder 35B-A3B · peculiar-ragdoll](data/v1/results/cyber-tiel-q4-k-xl.md#cyber-tiel-q4-k-xl-5802c29580ff) | UD-Q4_K_XL | 256K | Q8_0 | Text, CPU experts | Off | 372.6 / 57.8 | 249,036 | 136.3 / 30.4 |

Each model link opens the exact configuration. KV precision applies to both keys and values in these examples. Vision rows measure new text processing and generation with an image already in context. The AtomicChat row illustrates the 128K CUDA-drafter placement case. [All configurations](data/v1/results/README.md) · [Full curves](data/v1/checkpoints.csv) · [Model sources](docs/reproduce.md#model-sources)

## Key research findings

- **Context occupancy matters more for speed than the configured slot size in these tests.** Across all 191 configurations, median local PP fell **51.5%** and median TG fell **20.2%** from Initial to Near. In 80 compatible comparisons at the same 8,192 occupied positions, reserving a larger slot changed median PP by **−0.15%** and TG by **−0.06%**. The larger slots still reduced the minimum free VRAM observed during the full run by a median **348 MiB on CUDA** and **979 MiB on Radeon**. A larger slot mainly cost memory at the shared starting depth. Filling that slot was where speed fell.
- **The payoff from speculation depends on the model and depth.** Across 17 matched Qwen3.8-27B comparisons, MTP raised median Near TG by **76.8%**. Across eight Cyber Tiel Coder 35B-A3B UD-IQ4_XS comparisons, its median advantage went from **+15.4% at Initial** to **−5.9% at Near**. Seven matched Inkling 2 Mini DSpark comparisons gained **39.6% median Near TG**, even though two started slower and pulled ahead at the next measured depth. A short-context speedup can give the wrong answer for a long session.
- **Placement determines which configurations have enough headroom.** Cyber Tiel Coder 35B-A3B UD-IQ4_XS reached **249,036 occupied positions** in both text and vision without CPU expert offload, at about **176 local PP / 35 TG** with speculation off. The larger Q4_K_XL example uses CPU expert offload at the same depth. On Inkling 2 Mini AtomicChat, moving the 128K vision configuration’s DSpark drafter from Radeon to CUDA recovered about **791 MiB** of minimum Radeon headroom, with **15.5–18.2%** lower TG at four shared depths. Measure each device separately when choosing where to put draft or projector weights.

## Benchmark methodology

**Allocated capacity** is the number of positions the server reserves for a context. **Occupied depth** is how much that slot already holds, including image positions in vision runs. A single throughput number hides what happens between an almost empty slot and a long conversation.

Each curve starts at **8,192 occupied positions**, then measures **25%, 50%, and 75%** of allocated capacity where distinct. The 25% checkpoint coincides with Initial at 32K. The final **Near** checkpoint depends on slot size and leaves enough room for the probe, generation, and a safety reserve. The server builds context incrementally in one slot, extends a common prefix, and verifies how much of that prefix it reuses.

| Metric | What it measures |
| --- | --- |
| Local PP | How quickly the server processes 512 new text positions after reusing the occupied prefix. |
| Interval PP | How quickly the server adds committed prompt positions between two measured depths. It includes the previous probe once and the subsequent bulk expansion. Initial has no interval. |
| TG | How quickly the server generates the subsequent 256 tokens in the same request. |
| Cumulative incremental PP | The rate for all committed prompt work used to build the context up to that point. It combines new positions and their measured processing time, excluding generation, cache repair, and cooldowns. |
| Cold prefill PP | The prompt-processing rate from an empty slot. The standardized text runs record this for the first 8,192 positions. Vision runs report their mixed image seed separately. |

Hardware telemetry records device activity, temperatures, power, and memory. Validation checks include per-GPU free VRAM, Radeon memory residency, process swap, and completion of the configured workload. [Detailed methodology](docs/methodology.md) · [Telemetry fields and archive](data/v1/README.md#telemetry)

## Detailed results and datasets

- Browse the [configuration index](data/v1/results/README.md) by model and quantization for per-depth rates and configuration IDs.
- Download [checkpoint measurements](data/v1/checkpoints.csv), [effective server arguments and metadata](data/v1/metadata.json), or the [compressed raw telemetry](data/v1/telemetry.tar.gz). The [data dictionary](data/v1/README.md) explains how to join the files.

## Reproducibility

Follow the [reproduction guide](docs/reproduce.md) for model sources, the pinned engine, workload replay, and table and figure generation from the public data.

## Limitations and historical research

Read the [historical archive](legacy/README.md) for earlier cold-prefill tests, backend investigations, and engine comparisons under their original measurement methods.

These results describe one hardware setup, one pinned engine, and the tested workloads. Complete curves show operation at the measured depths with the configured reserve. Stability at a completely full slot, throughput on other hardware, and model quality fall outside the study. Short telemetry phases can have sparse sensor readings. [Interpretation and limitations](docs/analysis.md)
