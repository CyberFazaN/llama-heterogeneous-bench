# Heterogeneous inference with llama.cpp

Measurements on an **RTX 4060 Laptop GPU (8 GB, CUDA)** and an **RX 6900 XT (16 GB, Thunderbolt 4)**. We split contiguous layers across the cards, tune key and value cache precision and measure how quickly the server processes new text and generates replies as the context fills.

[Offline research explorer](heterogeneous-inference-showcase.html) · [Backend comparison](BACKENDS.md) · [Architecture and placement](FINDINGS.md) · [Method and reproduction](METHOD.md)

## Reference results

The reference weights are Unsloth UD-IQ4_XS for [Qwen3.8 27B](results/qwen3.8-27b.md), [Inkling 2 Mini](results/inkling-2-mini.md) and [Qwen4 35B-A3B](results/qwen4.md). The tables show independently optimized layouts on **Vulkan b13115** and **ROCm/HIP b13319**. They measure performance and fit, without ranking model quality.

**PP / TG** means local prompt processing and generation in tokens/s. At each occupied depth we add 512 text positions and generate 256 tokens. Vision rates exclude image encoding. MTP is embedded multi-token prediction. DSpark uses an external drafter. Compare speeds at equal depths. Allocation includes space beyond the last probe. Q8 means Q8_0 and K means 1,024 positions.

<!-- reference -->
Across all releases the dataset covers **438 full curves**, of which **375** match qualified profiles. The [capacity selection](METHOD.md#evidence-classes) uses 376 runs after excluding controls and adding independently measured capacity results.

### GPU-resident layouts

All target layers and cache stay on the GPUs. RTX:RX counts logical split units. The † marks a capacity study result without a corresponding qualified profile.

| Model · mode | Radeon | K/V | RTX:RX | Allocated | PP / TG at 8,192 | Last occupied | Last PP / TG | ID |
|---|---|---|---:|---:|---:|---:|---:|---|
| Qwen3.8 · text | HIP | Q8/Q8 | 21:45 | 242,688 | 492.82 / 22.35 | 230,553 | 145.55 / 10.82 | `733d8c8d` |
| Qwen3.8 · vision | HIP | Q8/Q8 | 23:43 | 215,296 | 504.95 / 22.03 | 204,531 | 161.39 / 11.50 | `7983d2d9` |
| Qwen3.8 · MTP | HIP | Q8/Q8 | 23:43 | 216,064 | 474.28 / 44.65 | 205,260 | 152.17 / 21.19 | `80786cf7` |
| Qwen3.8 · MTP+vision | HIP | Q8/Q8 | 24:42 | 178,688 | 482.86 / 44.69 | 169,753 | 177.44 / 18.51 | `2cd295fd` |
| Inkling · text | Vulkan | F16/Q8 | 6:43 | 190,976 | 367.49 / 47.16 | 181,427 | 162.45 / 27.90 | `66dda487` |
| Inkling · vision | Vulkan | F16/Q8 | 6:43 | 189,440 | 373.37 / 43.53 | 179,968 | 163.13 / 28.09 | `5b9b6b2e` |
| Inkling · DSpark | Vulkan | F16/Q8 | 6:43 | 151,552 | 376.33 / 55.60 | 142,458 | 184.81 / 40.78 | `4cf8b639` |
| Inkling · DSpark+vision | Vulkan | F16/Q8 | 6:43 | 148,480 | 366.54 / 43.44 | 139,571 | 187.35 / 38.63 | `07a3eef8` |
| Qwen4 · text† | HIP | Q8/Q8 | 12:30 | 219,648 | 969.95 / 49.37 | 208,665 | 381.96 / 31.53 | `84b909d8` |
| Qwen4 · vision | Vulkan | F16/Q8 | 13:29 | 125,184 | 851.43 / 61.08 | 115,169 | 573.42 / 42.75 | `3837dd46` |
| Qwen4 · MTP | HIP | Q8/Q8 | 13:29 | 165,888 | 916.92 / 81.17 | 157,593 | 415.95 / 65.37 | `c29ed35c` |
| Qwen4 · MTP+vision | Vulkan | F16/Q8 | 14:28 | 86,016 | 776.63 / 79.75 | 77,414 | 579.13 / 77.48 | `971f2f32` |

**When generation matters more than capacity**, consider two shorter F16/F16 layouts. At 8,192 occupied positions, Inkling DSpark with vision on Vulkan (`c3633585`) generated 57.94 versus 43.44 tokens/s with 114,688 positions allocated. Qwen4 MTP on Vulkan (`d63fb30a`) generated 97.30 versus 81.17 tokens/s with 110,336 positions allocated. The Qwen4 comparison also changes backend and build.

### Qwen4 with CPU experts

Only routed expert tensors move to host memory. These pairs match mode, allocation and occupied depth. The cuts, expert sets, cache and builds vary. HIP uses Q8/Q8 and Vulkan uses F16/Q8. Host is peak mandatory MiB.

| Mode | Allocated | Occupied | Radeon | RTX:RX | CPU blocks | Host | PP / TG at 8,192 | PP / TG at stated depth | ID |
|---|---:|---:|---|---:|---:|---:|---:|---:|---|
| MTP+vision | 131,072 | 123,207 | HIP | 11:31 | 2 | 4,573 | 645.99 / 63.45 | 387.88 / 61.06 | `f82ae28b` |
| MTP+vision | 131,072 | 123,207 | Vulkan | 16:26 | 4 | 5,013 | 520.36 / 73.18 | 410.87 / 64.89 | `98890f56` |
| MTP | 196,608 | 186,777 | HIP | 14:28 | 2 | 4,345 | 649.02 / 78.34 | 337.82 / 63.05 | `e3246a08` |
| MTP | 196,608 | 186,777 | Vulkan | 15:27 | 5 | 5,292 | 454.57 / 62.89 | 320.80 / 65.67 | `0fcc7160` |
| MTP | 262,144 | 249,036 | HIP | 12:30 | 8 | 6,931 | 407.13 / 61.74 | 218.55 / 49.25 | `a291b09c` |
| MTP | 262,144 | 249,036 | Vulkan | 13:29 | 9 | 7,041 | 347.21 / 64.35 | 235.91 / 55.13 | `8af1b3ef` |
<!-- /reference -->

## Local agents and occasional images

* **Run independent jobs together when group completion matters.** Four Qwen3.8 requests on four Unified slots finished in 9.44 s versus 17.41 s sequentially. Median time to first text rose from 1.28 to 4.90 s. [Parallel workloads and memory limits](SERVING.md)
* **Keep one slot when agents take turns.** On Qwen4, returning to a 74,000-position session took 1.26 s to first text versus 47.68 s cold. Fixed KV with RAM caching reused 73,996 positions. [Session switching and eviction](SERVING.md#one-slot-with-ram-caching)
* **Budget host RAM and image latency for CPU Vision.** At 32K on Qwen3.8 HIP, adding a BF16 CPU projector left GPU reservations unchanged and raised peak mandatory host memory by 922 MiB. Cold image requests took 4.80–4.97 s. [Controlled measurements and compatibility checks](CPU-VISION.md)

These b13319 studies have separate [explorer views](heterogeneous-inference-showcase.html#service) and add no qualified profiles.

## Engineering findings

* **Choose the backend for the architecture and workload.** HIP accelerated deep Qwen3.8 prompt processing. Qwen4 text used different sparse attention graphs and favored Vulkan at depth. [Same-build controls](BACKENDS.md#same-build-controls)
* **Budget compute buffers alongside cache.** At 128K on Qwen3.8 HIP, symmetric Q8 saved 3,840 MiB of KV against F16 while CUDA compute grew by 501.50 MiB. Check the tighter GPU during work. [Memory measurements](BACKENDS.md#how-cache-savings-translate-into-working-memory)
* **Keep repeated layers together.** Inkling’s 6:43 split keeps its repeated core on Radeon, limiting crossings over Thunderbolt. [Layer placement](FINDINGS.md#dense-and-looped-architectures)
* **Measure draft acceptance and generation together.** At 24,576 positions on Qwen4, MTP raised TG from 60.54 to 93.53. An external drafter accepted tokens yet slowed TG to 45.03. [Speculation controls](FINDINGS.md#when-does-speculation-pay)
* **Tune expert placement for the expected depth.** At 256K, moving six instead of eight Qwen4 blocks to CPU on HIP saved 841 MiB of host RAM. TG fell from 54.33 to 47.09 at 75% occupancy but was nearly equal at the last checkpoint. [Block maps and margins](BACKENDS.md#qwen4-placement-at-fixed-service-levels)

## Same build, different Radeon backends

![Qwen3.8 27B F16 text at 23:43. HIP has higher local prompt processing with similar generation.](results/depth.svg)

On **Qwen3.8 27B** at 123,207 occupied positions, HIP processed new text at **221.50** tokens/s versus Vulkan at **131.38**. Generation was nearly equal at 15.29 and 15.28. On **Qwen4 35B-A3B**, HIP led early prompt processing, then fell behind. At 90,439 positions Vulkan delivered **795.12 / 58.51** versus HIP **615.47 / 40.62** tokens/s.

![Qwen4 F16 text at 13:29. Vulkan leads generation throughout and prompt processing at depth.](results/qwen4-depth.svg)

Both comparisons use llama.cpp b13319 and hold weights, allocation, cut and F16 cache fixed within each pair. The graph can change with backend. Markers are measurements. K means 1,024 positions.

Download the [offline explorer](heterogeneous-inference-showcase.html) to compare up to six curves. [Initial probes](results/preliminary.md) at 320K–512K reached only 8,960 positions. Forecasts and transferred layouts carry no independent qualification.

[Full checkpoints](data/checkpoints.csv) · [Data dictionary](data/README.md) · [Historical series](archive/heterogeneous-inference/README.md) · [License](LICENSE)
