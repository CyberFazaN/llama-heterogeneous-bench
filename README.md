# How much context can two different GPUs serve?

This project optimizes local llama.cpp inference on an **8 GB RTX 4060 Laptop GPU** and a **16 GB RX 6900 XT** connected over Thunderbolt 4. We want long prompts to fit, new input to process quickly and generated text to arrive at a usable rate. The best layout depends on which of those matters most.

The two cards have independent memory budgets. We place contiguous layers on CUDA and Vulkan, choose key and value cache precision separately, and test whether a draft model earns its memory cost. When a mixture-of-experts model outgrows either GPU, moving selected routed experts to the CPU can keep attention and its cache on the cards.

**15 December 2026 · llama.cpp b13115 · single slot**
[Findings and comparisons](FINDINGS.md) · [Hardware, method and reproduction](METHOD.md) · [All measured checkpoints](data/checkpoints.csv) · [Historical research](archive/heterogeneous-inference/README.md)

## A long prompt changes the decision

![Cyber Tiel at equal occupied depths. MTP generates faster while the text control processes prompts faster.](results/depth.svg)

With Cyber Tiel Coder at **249,036 occupied positions**, the MTP layout generated **51.38 tokens/s** against **37.12** for plain text. Local prompt processing fell from **197.99 to 169.51 tokens/s**. Both allocated 262,144 positions with F16 cache and no CPU experts. Their GPU cuts differed by one unit. Markers are measurements, lines connect them. [Matched speculation controls on Qwen4](FINDINGS.md#when-does-speculation-pay) isolate the choice more closely.

## Starting points for different workloads

PP / TG means local prompt processing and token generation in tokens/s. Each pair starts at the stated occupied depth, before adding 512 text positions and generating 256 tokens. **75% refers to the allocation in that row.** Compare like depths when evaluating speed. K in capacity labels means 1,024.

| Configuration ID and use | Allocated | CUDA:RADV | CPU blocks | PP / TG at 8,192 | PP / TG at 75% | Near depth | Near PP / TG |
|---|---:|---|---:|---:|---:|---:|---:|
| `c4dfa074` Cyber Tiel IQ4_XS text | 262,144 | 13:29 | 0 | 817.32 / 79.55 | 240.83 / 43.56 | 249,036 | 197.99 / 37.12 |
| `93462aa2` Cyber Tiel IQ4_XS MTP | 262,144 | 14:28 | 0 | 764.48 / 93.35 | 209.14 / 50.15 | 249,036 | 169.51 / 51.38 |
| `8af1b3ef` Qwen4 Unsloth IQ4_XS MTP, mixed KV | 262,144 | 13:29 | 9 | 347.21 / 64.35 | 256.93 / 55.50 | 249,036 | 235.91 / 55.13 |
| `b282b812` Qwen4 Unsloth IQ4_XS MTP + vision | 131,072 | 13:29 | 4 | 511.97 / 72.68 | 393.08 / 74.26 | 123,207 | 382.19 / 63.85 |
| `4a0cf3e2` Inkling AtomicChat AD-IQ4_XS DSpark | 131,072 | 6:43 | 0 | 402.00 / 54.83 | 237.51 / 48.48 | 123,207 | 203.19 / 45.63 |
| `bea8439d` Qwen3.8 Unsloth UD-IQ4_XS MTP | 131,584 | 23:43 | 0 | 399.64 / 43.45 | 145.28 / 26.98 | 123,688 | 117.66 / 24.57 |

Rows use F16 keys and values unless marked mixed (Q8_0 values). MTP uses the model's embedded multi-token prediction head. DSpark uses an external drafter. Vision rates measure text after image setup. Different tokenizers, model capabilities, prompts at each depth and draft acceptance limit cross-model rankings.

## Explore the evidence

The current selection has **226 qualified curves and 1,127 paired measurements**. Each family table gives the exact GPU cut, routed CPU block IDs, projector device, minimum free VRAM, mandatory host memory and deep rates. Maxima describe this selection. Search the [configuration data](data/qualified.json) or CSV by ID.

| Family and full tables | GPU placements without CPU experts | With CPU experts | Largest qualified allocation |
|---|---:|---:|---:|
| [Qwen4-35B-A3B](results/qwen4.md) | 25 | 79 | 262,144 |
| [Cyber Tiel Coder 35B-A3B](results/cyber-tiel-35b-a3b.md) | 11 | 25 | 262,144 |
| [Qwen3.8-27B](results/qwen3.8-27b.md) | 48 | 0 | 191,744 |
| [Inkling 2 Mini](results/inkling-2-mini.md) | 38 | 0 | 210,688 |

**Capacity boundary.** The [93 preliminary Qwen4 layouts](results/preliminary.md) allocated 320K–512K and reached only **8,960 positions**. The longest qualified b13115 allocation here is 256K, with the last pair ending at 249,804. Forecasts, transferred layouts and [research controls](data/controls.json) are outside the counts above.

Run `python3 tools/report.py --check` to validate the public data and `python3 -B tools/layout.py 8af1b3ef` to inspect a placement command. Neither starts inference. Read the [reproduction notes](METHOD.md#reconstruct-a-layout) before adapting it.

The [earlier campaign](archive/heterogeneous-inference/README.md) preserves 300 curves on b12933, b13013 and b13058, including different quantizations and resource policies. Its 512K allocations belong to that series. [License](LICENSE)
