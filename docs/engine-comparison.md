# Upstream, Unsloth and InkWeave

Upstream b12881 remains the reference for this RTX 4060 Laptop + Thunderbolt RX 6900 XT system. The two alternate builds showed useful results on specific workloads, while upstream covered all six targets and the widest validated feature matrix in this study.

| Engine | Tested source |
| --- | --- |
| Upstream | [b12881](https://github.com/ggml-org/llama.cpp/commit/779b413a673d8c05b3be7c7108bf5d5e45841f9b), `779b413a673d8c05b3be7c7108bf5d5e45841f9b` |
| Unsloth | [b12858-mix-86f7dbf](https://github.com/unslothai/llama.cpp/releases/tag/b12858-mix-86f7dbf), assembled source `35002c6ef6f78c1014f06f26ee2bd7c20d2389d1`. Source archive SHA-256 `dace918dbbe302bb19fd6a63788f2e7c82652c1ebf4b4d043bf92199defac1e3`. Use the release source asset. The Git release tag identifies the packaging repository. |
| InkWeave | [inkling-vulkan commit](https://github.com/y0uq/Inkweave/commit/dceee7e53aca0e807c9d323b5ac680ec4a96849c) `dceee7e53aca0e807c9d323b5ac680ec4a96849c` |

Both alternate builds used Release, native CPU, CUDA SM 89 and Vulkan, with static project libraries and the bundled UI disabled. Use the same [server settings and workload checks](methodology.md) and resolve device identifiers separately for each build. Enable `--jinja --no-warmup --no-context-shift` for the engine comparisons and use the exact split, cache and draft settings below. Benchmarks used the stock GPU-only layer configuration and the default backend settings. InkWeave’s host-expert and CPU-projector presets were outside the scope.

## Qwen3.8 27B Unsloth UD-Q4_K_M

The populated text comparisons used 26,150 or 78,579 cold prompt evaluations and 143 output evaluations. CUDA:Radeon was 36:64 for 32K draft-off and 30:70 for the others. Batch was 512 throughout, with microbatch 256 at 32K and 128 at 96K. MTP depth was 2, with draft K/V matching target K/V. Each cold MTP arm accepted 94/96 proposals. The output checks passed.

| Capacity and mode | Engine | Cold PP / TG (tok/s) | Cold / cached wall (s) | Radeon free min. (MiB) | Active Radeon gap (MiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| 32K F16, off | Upstream | 523.40 / 17.89 | 57.91 / 7.99 | 4,670 | 0.0 |
| 32K F16, off | Unsloth | 522.96 / 18.11 | 57.87 / 7.94 | 4,670 | 0.0 |
| 32K F16, off | InkWeave | 528.26 / 17.78 | 57.51 / 8.08 | 4,672 | 0.0 |
| 32K F16, MTP | Upstream | 410.49 / 40.55 | 67.22 / 3.56 | 2,942 | 0.0 |
| 32K F16, MTP | Unsloth | 409.72 / 40.16 | 67.37 / 3.60 | 2,942 | 0.0 |
| 32K F16, MTP | InkWeave | 413.73 / 38.63 | 66.91 / 3.70 | 2,739 | 0.0 |
| 96K Q8_0, off | Upstream | 242.77 / 15.59 | 332.82 / 9.31 | 2,282 | 39.5 |
| 96K Q8_0, off | InkWeave | 224.78 / 16.12 | 358.46 / 9.01 | 2,498 | 0.0 |
| 96K Q8_0, MTP | Upstream | 215.51 / 27.96 | 369.74 / 5.44 | 1,140 | 64.4 |
| 96K Q8_0, MTP | InkWeave | 201.56 / 30.75 | 394.55 / 4.89 | 1,313 | 0.0 |

At 32K, neither alternate build established a practical advantage on the populated text workload. At 96K, InkWeave ran without an observed residency gap and finished cached MTP in 4.89 s versus 5.44 s. Its cold requests took 6.7–7.7% longer. The upstream 96K controls produced correct output with zero process swap, but their requested-minus-resident gaps persisted from prefill through the cached request and reset. Those controls failed this study’s residency screen. Earlier validated upstream profiles remain historical measurements under their recorded conditions. There is no matched 96K Unsloth engine arm.

A separate 32K F16 image pilot with MTP at 5,120 occupied positions produced the correct image answers on both upstream and InkWeave. Cold wall was 16.29 → 13.99 s and peak Radeon use increased by about 203 MiB. Both evaluated 137 output tokens and accepted 90/92 drafts. This single short pair establishes a measured result for its fixture, with no populated vision comparison.

## Inkling 2 Mini AtomicChat AD-Q4_K

The AtomicChat target uses unscaled experts. Its 32K F16 text comparison used 26,148 cold positions and matched the actual CUDA/Radeon target and KV placement at nominal 6:43 upstream and 6:19 on the Unsloth mix. Both used 1024/256 batch, and the draft arms used the same modern sidecar at depth 3 on Radeon. Visible output matched. Generated token counts differed.

| Mode | Engine | Cold PP / TG (tok/s) | Cold / cached wall (s) | Cold / cached output tokens | Peak Radeon (MiB) | Cold accepted / offered |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| off | Upstream | 709.36 / 37.48 | 42.82 / 6.55 | 223 / 234 | 13,328 | — |
| off | Unsloth | 623.35 / 43.14 | 47.45 / 5.97 | 237 / 229 | 13,153 | — |
| DSpark | Upstream | 661.73 / 58.11 | 43.54 / 4.24 | 233 / 230 | 14,387 | 164/204 |
| DSpark | Unsloth | 613.05 / 64.29 | 46.35 / 4.69 | 237 / 319 | 14,027 | 165/213 |

The Unsloth mix delivered 10.6% higher cold TG with DSpark and used about 360 MiB less peak Radeon VRAM in that pair, with zero observed residency gap or swap. Cold wall increased 6.5%. The cached DSpark turn generated 319 evaluations on the mix versus 230 upstream, and its observed wall time was longer despite higher TG. The draft-off cached arm was faster on the mix. Higher-context or vision behavior on this build remains unmeasured for AtomicChat.

## Compatibility and source findings

- **Unsloth scaled experts:** The tested mix reported 25/25 layers offloaded for Inkling Unsloth, yet mapped 8,124 MiB of model buffers to the host, including the normal embedding. At 6:19 it matched the CUDA weight allocation at 3,453 MiB and placed only 4,253 MiB of target weights on Radeon. Those arms stopped before inference. Source and the loader trace show that this build’s Vulkan backend rejects scaled matmul during placement. The OrcaRouter target has the same class of scaled NVFP4 experts. Its 7,290 MiB of scaled tensors alone would exceed the observed 7,730 MiB free CUDA budget once the 512 MiB reserve is included. This is a fit estimate from the tensor inventory, with measured host fallback on the Unsloth target. AtomicChat has no scaled expert tensors. The upstream pin already includes the scaled Vulkan path. [Upstream scaled matmul #29791](https://github.com/ggml-org/llama.cpp/pull/29791)
- **Split semantics:** The Unsloth mix chooses the weight cut among 24 physical blocks plus the output rank, while upstream’s 6:43 cut is expressed against expanded visits and output. Copying 6:43 directly to the mix assigns four prelude blocks to CUDA instead of the six used by upstream in this comparison. Match logged GPU weight and KV buffers when comparing engines. [Unsloth placement #396](https://github.com/unslothai/llama.cpp/pull/396)
- **InkWeave architecture and drafts:** All three tested Inkling targets report `inkling2_loop`. The pinned InkWeave loader rejected that architecture before inference. Its older loop graph is registered under `inkling2`, and its legacy DSpark path expects padded `markov_w1` and `dspark_hidden_out`. The tested modern sidecars have a different tensor layout. Source inspection found that a port would span architecture registration, tensor and cache layout, placement and the draft graph. No adapted build was measured. The Unsloth mix supports the modern AtomicChat sidecar and has a separate legacy loader path in source. Legacy sidecars were outside the benchmark. [Unsloth target compatibility #395](https://github.com/unslothai/llama.cpp/pull/395) · [Unsloth drafter compatibility #405](https://github.com/unslothai/llama.cpp/pull/405)
- **Attention paths:** The Unsloth mix contains a dedicated CUDA banded-attention path and chunked fallback for relative bias. Its presence does not establish a Radeon speedup. InkWeave’s specialized Vulkan banded path requires RDNA 4 and compatible cooperative-matrix support. Navi 21 on this host cannot dispatch it. The measurements do not attribute the observed differences to an individual kernel. [Unsloth relative-bias #385](https://github.com/unslothai/llama.cpp/pull/385) · [Unsloth CUDA banded attention #386](https://github.com/unslothai/llama.cpp/pull/386)

The results support upstream for this set of hardware and assets. The alternate builds provided narrower benefits without replacing the upstream combination of resident placement, model support and validated features. [Engine measurement data](../benchmarks/engine-comparisons.csv) · [AtomicChat upstream controls](../benchmarks/inkling/dspark-samples.csv)
