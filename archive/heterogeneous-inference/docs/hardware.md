# Hardware and engine

| Component | Unified v1 environment |
| --- | --- |
| Internal GPU | GeForce RTX 4060 Laptop GPU, 8 GB GDDR6, CUDA, NVIDIA driver 620.73.04 |
| External GPU | Radeon RX 6900 XT, 16 GB GDDR6, Navi 21, Linux amdgpu with RADV Vulkan |
| External link | Thunderbolt 4, negotiated two 20 Gb/s lanes per direction on the test host |
| Host | Intel Core i9-13900H, 14 cores (6P + 8E), 20 threads, 48,938,160 KiB OS-visible RAM |
| System | Arch Linux x86-64, kernel `7.3.6-arch1-2` |
| Engine | Upstream llama.cpp b12933, `51b2562cd0db941d14dd58b39ccdd84c3ecd1086`, GNU 16.2.1 |

The pinned binary and environment fingerprint are in the release metadata. The campaign export identifies RADV and the kernel driver. The exact Mesa and CUDA toolkit versions listed in the historical reports describe those earlier builds.

Of 191 target layouts, 189 split layers across CUDA and Radeon and two run on Radeon alone. GPU split weights map to discrete cuts. Inspect reported tensor, cache, compute, projector and draft locations for each run. Some configurations deliberately place selected Cyber Tiel routed-expert weights on the CPU. The normal host-mapped input embedding is present independently of those overrides. Expected GPU allocation and sampled residency were checked through the workload.

Device ordinals are installation-specific. Use `llama-server --list-devices` and choose the CUDA alias for the NVIDIA card and the RADV Vulkan alias for the RX 6900 XT. The NVIDIA GPU can have a separate Vulkan alias and the integrated Intel GPU can also be listed.

In the archived transfer study, host-staged CUDA → Radeon copies took 54.8 µs at 20 KiB and 2.825 ms at 5 MiB (medians). The Thunderbolt link rate describes raw signalling. The v1 campaign measures end-to-end server phases and does not isolate Thunderbolt or any specific transfer or kernel as the cause of the context-depth curves. [Transfer experiment and hardware references](../legacy/docs/hardware-and-backends.md) · [Upstream source revision](https://github.com/ggml-org/llama.cpp/commit/51b2562cd0db941d14dd58b39ccdd84c3ecd1086)

## Follow-up engine provenance

The follow-up retains the same physical GPU pair, CPU and OS-visible RAM. The recorded kernel and NVIDIA driver versions match the original release. Engine build, process-loaded library digests and environment fingerprints are recorded together.

| Build | Upstream source revision | Measured cohort |
| --- | --- | --- |
| b13013 | [489b7443e8611f256bef3bdd0d3344ec4510060d](https://github.com/ggml-org/llama.cpp/commit/489b7443e8611f256bef3bdd0d3344ec4510060d) | Qwen4-35B-A3B UD-IQ4_NL and Cyber Tiel Coder 35B-A3B UD-IQ4_XS |
| b13058 | [f10ff3b6aa41c29f3364f78391656225113374af](https://github.com/ggml-org/llama.cpp/commit/f10ff3b6aa41c29f3364f78391656225113374af) | Qwen4-35B-A3B UD-IQ4_NL and Cyber Tiel Coder 35B-A3B UD-IQ4_XS |

The recorded server executable digest is shared by b13013 and b13058. Build strings, environment fingerprints and linked or loaded library digests retain the runtime distinction. [Follow-up build metadata](../data/follow-up/metadata.json) · [Configuration and telemetry records](../data/follow-up/README.md)
