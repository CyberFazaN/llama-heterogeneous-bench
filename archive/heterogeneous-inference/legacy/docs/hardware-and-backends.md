# Hardware and backends

The i9-13900H has 14 cores (6 performance and 8 efficiency) and 20 threads. The test OS reported approximately 46 GiB usable RAM. The RTX 4060 Laptop GPU has 8 GB GDDR6. The RX 6900 XT has 16 GB GDDR6 and uses the Navi 21 / gfx1030 target. [Intel specifications](https://cdrdv2-public.intel.com/843334/Intel-Core-Comparsion.pdf#page=3) · [NVIDIA specifications](https://www.nvidia.com/en-us/geforce/laptops/40-series/) · [AMD specifications](https://www.amd.com/en/products/graphics/desktops/radeon/6000-series/amd-radeon-rx-6900-xt.html)

The RTX negotiated PCIe 16 GT/s ×8 under load. The Radeon endpoint’s local ×16 link terminates at the enclosure bridge. The Thunderbolt 4 host path negotiated two 20 Gb/s lanes in each direction. The effective application path includes PCIe tunneling, driver overhead and staging. [Linux Thunderbolt sysfs ABI](https://www.kernel.org/doc/html/v6.16/admin-guide/abi-testing-files.html)

## Transfer experiment

Serialized ggml transfers on b12866 verified the payload and warmed each path five times. At 64 MiB the pageable host-to-Radeon and Radeon-to-host rates were 2.44 and 3.24 decimal GB/s. The internal CUDA reference measured 11.85 and 12.52 GB/s in the same directions.

| Host-staged copy | 20 KiB median / p95 | 5 MiB median / p95 | 64 MiB median / p95 |
| --- | ---: | ---: | ---: |
| CUDA → Radeon | 54.8 / 57.9 µs | 2.825 / 2.913 ms | 36.238 / 36.466 ms |
| Radeon → CUDA | 47.1 / 74.0 µs | 2.211 / 2.324 ms | 30.195 / 30.542 ms |

A Qwen 30:70 scheduler trace on both revisions showed CPU → CUDA → RADV, with the layer-19 output crossing to Radeon. Its F32 width of 5,120 accounts for 20 KiB per decode token and 5 MiB per full 256-token microbatch. The trace omitted some inputs and gives buffer sizes. End-to-end transfer time, overlap and verifier synchronization require separate measurements. CUDA peer access cannot establish peer access to a RADV device. [Transfer measurements](../benchmarks/transfers.csv)

## Placement and memory checks

- Resolve the two physical GPUs from the build’s device list. The NVIDIA card may also appear under Vulkan, and the Intel iGPU may share system memory. Device ordinals can change when the eGPU reconnects.
- Inspect model, K/V, recurrent state, compute buffers and vision/draft buffers on each GPU. Layer split weights select discrete boundaries. Moving one Qwen attention layer at 64K moved 256 MiB of F16 KV in one test.
- Compare driver free VRAM and backend budgets independently. An idle sample reported 7,857 MiB CUDA backend total, 8,188 MiB NVIDIA driver total and 16,384 MiB Radeon backend total. Preserve a reserve on each card. Selected profiles used a 512 MiB sample floor.
- Normal host embeddings were approximately 682 MiB for Qwen, 469 MiB for Inkling Unsloth and AtomicChat, and 362 MiB for Inkling OrcaRouter. Compare loader placement against this expectation even when the offload count is full.
- Watch Radeon process VRAM requested versus resident, GTT, and process swap through prefill and decode. GTT includes staging allocations. A requested/resident gap flags a residency problem without identifying the affected tensor. Sampling can miss transient peaks. [AMDGPU memory telemetry](https://docs.kernel.org/gpu/amdgpu/driver-misc.html)

The pin already includes the scaled Vulkan matmul change that resolved the tested multi-GiB Inkling host fallback. Other weight formats can take different dispatch paths. The cited issue reports provide context for the historical failure and the distinct NVFP4 case. [Scaled Vulkan matmul #29791](https://github.com/ggml-org/llama.cpp/pull/29791) · [Issue #33369](https://github.com/ggml-org/llama.cpp/issues/33369) · [Issue #33326](https://github.com/ggml-org/llama.cpp/issues/33326)
