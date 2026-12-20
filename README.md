# Heterogeneous inference with llama.cpp

Single-slot measurements on an **RTX 4060 Laptop GPU (8 GB, CUDA)** and an **RX 6900 XT (16 GB, Thunderbolt 4)**. We split contiguous layers across the cards, tune key and value cache precision and measure how quickly the server processes new text and generates replies as the context fills.

[Offline research explorer](heterogeneous-inference-showcase.html) · [Backend comparison](BACKENDS.md) · [Architecture and placement](FINDINGS.md) · [Method and reproduction](METHOD.md)

Download the HTML and open it locally to compare up to six curves, memory budgets and exact block maps. All data and scripts are embedded.

## Same build, different Radeon backends

![Qwen3.8 27B F16 text at 23:43. HIP has higher local prompt processing with similar generation.](results/depth.svg)

On **Qwen3.8 27B** at 123,207 occupied positions, HIP processed new text at **221.50** tokens/s versus Vulkan at **131.38**. Generation was nearly equal at 15.29 and 15.28. On **Qwen4 35B-A3B**, HIP led early prompt processing, then fell behind. At 90,439 positions Vulkan delivered **795.12 / 58.51** versus HIP **615.47 / 40.62** tokens/s.

![Qwen4 F16 text at 13:29. Vulkan leads generation throughout and prompt processing at depth.](results/qwen4-depth.svg)

Both comparisons use llama.cpp b13319 and hold weights, allocation, cut and F16 cache fixed within each pair. The graph can change with backend. Markers are measurements. K means 1,024 positions.

## Reference layouts

These Unsloth UD-IQ4_XS releases provide a common reference for each model. We did not rank weight quality. The layouts below use **Vulkan on b13115** or **ROCm/HIP on b13319**. They were optimized independently.

**PP / TG** gives local prompt processing and token generation in tokens/s. Each probe adds 512 text positions and generates 256 tokens. The final depth depends on allocation. Compare speed at equal occupied depths.

<!-- reference -->
| Model · mode | Radeon | K/V | RTX:RX · CPU¹ | Allocated | PP / TG at 8,192 | Last occupied | Last PP / TG | ID |
|---|---|---|---:|---:|---:|---:|---:|---|
| Qwen3.8 · text | HIP | Q8/Q8 | 21:45 · 0 | 242,688 | 492.82 / 22.35 | 230,553 | 145.55 / 10.82 | `733d8c8d` |
| Qwen3.8 · MTP | HIP | F16/F16 | 23:43 · 0 | 125,952 | 476.54 / 45.54 | 115,875 | 219.11 / 29.62 | `99a5e074` |
| Qwen3.8 · MTP | HIP | Q8/Q8 | 23:43 · 0 | 216,064 | 474.28 / 44.65 | 205,260 | 152.17 / 21.19 | `80786cf7` |
| Qwen3.8 · MTP+vision | HIP | Q8/Q8 | 24:42 · 0 | 178,688 | 482.86 / 44.69 | 169,753 | 177.44 / 18.51 | `2cd295fd` |
| Inkling · text | Vulkan | F16/Q8 | 6:43 · 0 | 190,976 | 367.49 / 47.16 | 181,427 | 162.45 / 27.90 | `66dda487` |
| Inkling · DSpark | Vulkan | F16/Q8 | 6:43 · 0 | 151,552 | 376.33 / 55.60 | 142,458 | 184.81 / 40.78 | `4cf8b639` |
| Inkling · DSpark+vision | Vulkan | F16/F16 | 6:43 · 0 | 114,688 | 373.38 / 57.94 | 105,512 | 208.25 / 38.72 | `c3633585` |
| Qwen4 · text | HIP | Q8/Q8 | 12:30 · 0 | 219,648 | 969.95 / 49.37 | 208,665 | 381.96 / 31.53 | `84b909d8` |
| Qwen4 · MTP | HIP | Q8/Q8 | 13:29 · 0 | 165,888 | 916.92 / 81.17 | 157,593 | 415.95 / 65.37 | `c29ed35c` |
| Qwen4 · MTP+vision | Vulkan | F16/Q8 | 14:28 · 0 | 86,016 | 776.63 / 79.75 | 77,414 | 579.13 / 77.48 | `971f2f32` |
| Qwen4 · MTP | HIP | Q8/Q8 | 14:28 · 2 | 196,608 | 649.02 / 78.34 | 186,777 | 337.82 / 63.05 | `e3246a08` |
| Qwen4 · MTP | Vulkan | F16/Q8 | 15:27 · 5 | 196,608 | 454.57 / 62.89 | 186,777 | 320.80 / 65.67 | `0fcc7160` |
| Qwen4 · MTP | Vulkan | F16/Q8 | 13:29 · 9 | 262,144 | 347.21 / 64.35 | 249,036 | 235.91 / 55.13 | `8af1b3ef` |
<!-- /reference -->

¹ The cut counts logical units on RTX and Radeon before routed expert overrides. CPU counts blocks with routed experts on the host. Q8 means Q8_0. Vision rates exclude image encoding.

* **[Qwen3.8 27B](results/qwen3.8-27b.md)** uses embedded multi-token prediction (MTP). F16 MTP gives 29.62 TG at 115,875 occupied positions. Symmetric Q8 extends the range and supports vision at 178,688 positions.
* **[Inkling 2 Mini](results/inkling-2-mini.md)** keeps the repeated layers together on Radeon. Its external DSpark drafter improves early generation at the cost of context space.
* **[Qwen4 35B-A3B](results/qwen4.md)** fits 165,888 positions with MTP on GPU. At 196,608, HIP needs fewer CPU blocks in the selected pair. Vulkan generates faster at the last checkpoint. At 262,144 the nine-block Vulkan layout reaches 249,804 positions including the reply.

[Initial-only probes](results/preliminary.md) at 320K–512K reached just 8,960 positions. Forecasts and inherited layouts carry no independent qualification. [All full checkpoints](data/checkpoints.csv) · [Historical series](archive/heterogeneous-inference/README.md) · [License](LICENSE)
