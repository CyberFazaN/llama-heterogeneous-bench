# Optimization findings

Runtime placement produced the reproducible gains on this hardware. Source experiments were isolated per candidate, checked against CPU operator references where applicable, and evaluated with model requests. The newer stock comparison ran at `75bfc7de2e3ef91254aae7dac51a382465b66e76` and is a single alternate-revision screen. The default recommendations use b12881.

## Runtime and backends

| Comparison | Result | Interpretation |
| --- | --- | --- |
| Qwen, 8K occupied, CUDA + RADV → dual Vulkan | PP 610.82 → 195.90, TG 20.49 → 16.94 | Same model and KV allocations. The test did not attribute the regression to kernels, launch costs or synchronization. |
| Qwen, microbatch 256 → 512 | +2.3% PP, −0.6% TG, −1.1% wall | CUDA and Radeon compute scratch doubled. Raising logical batch alone showed no useful change. |
| Qwen graphics queue | +0.03% PP, −0.29% TG | Greedy output matched. Leave `GGML_VK_ALLOW_GRAPHICS_QUEUE` unset for the reference. |
| Inkling graphics queue and larger submission groups | Small or inconsistent changes | `GGML_VK_MAX_NODES_PER_SUBMIT=200` produced +0.2% PP and −4.8% TG on an output-capped diagnostic. |
| Inkling projector CUDA → RADV | Image encode 505 → 511 ms, wall 59.73 → 60.22 s | Both passed the color probe. Radeon placement shifted about 650 MiB of allocation to the more heavily loaded card. |
| Inkling newer stock | PP 652.58 → 660.08, TG 36.21 → 36.62, wall 46.21 → 45.68 s | Exact captured cold response events matched. A roughly 1% single-run change gives limited evidence of improvement. |

HIP was unavailable with the local gfx1030 toolchain and rocBLAS setup. Mixed CUDA + HIP remains unmeasured. The mixed-server Vulkan performance logger asserted during startup even with `GGML_VK_DISABLE_ASYNC` set. That limited kernel attribution. Routine generation used the standard backend without the profiler.

## Source and backend trials

| Isolated change | Evidence | End-to-end result |
| --- | --- | --- |
| Qwen Vulkan F32 RMSNorm + Scale | Five operator cases passed. Enabled and disabled builds matched 192 greedy IDs. Inference fusion coverage was unmeasured. | PP +0.50%, TG −0.23%, wall −0.20%. |
| Qwen Navi 21 dense K-quant matrix-vector workgroup selector | Five operator cases passed, including Q5_K verification width three. Greedy IDs matched. | PP −1.18%, TG −0.30%, wall +0.83%. |
| Inkling per-visit state alignment | AMD-first weights stayed fixed. State mismatches fell 24 → 0 and graph splits 483 → 3. | Diagnostic TG 5.96 → 38.83. Corrected layout still trailed stock 6:43 at 45.08 TG. All three diagnostics reached the output cap before a valid visible answer. |
| Inkling bias-normalized top-k fusion | Two CPU reference checks and a confirmed real Vulkan dispatch. Cold recall output matched, with 219 → 221 output evaluations. | TG +1.26%, wall +0.24%. |
| Inkling indexed split-K Flash Attention | Four operator shapes passed. Confirmed reducer hit in a real-model diagnostic. Matched 219-evaluation recall on both arms. | PP +0.40%, TG +0.55%, wall −0.42%. |

These small changes were on the order of session variation or carried a memory or correctness tradeoff. The placement fix addressed a poor cut, and the stock CUDA-first cut already had state locality. [Top-k fusion #32957](https://github.com/ggml-org/llama.cpp/pull/32957) · [Split-K reduction #33267](https://github.com/ggml-org/llama.cpp/pull/33267) · [RDNA2 workgroup research](https://github.com/therattto/GSllama)

## Speculative decoding

For Qwen, depth 2 increased 8K cold TG from 20.53 to 34.70 and cached TG from 20.47 to 38.49 tok/s. Cold first content was 18% slower. Cached total time fell from 10.22 to 5.89 s. The outputs diverged. Depth 3 raised short-code TG again, but analysis acceptance fell from 106/170 at depth 2 to 113/233. The bounded n-gram policy proposed zero tokens on both tested workloads. A top-log-probability probe near the first code divergence found a small ordering reversal. This is compatible with shape-dependent numerical sensitivity. The experiment could not identify a verifier defect.

For Inkling, placing the drafter on the same Radeon as the repeated core is the stronger result because both draft placements produced matching visible and reasoning sequences at equal depth. The draft-off comparisons used different reasoning lengths and cannot isolate engine speed. [Inkling draft configuration](inkling.md)

Further experiments should measure active cross-backend transfers, graph splits and verifier waits independently. For source changes, first verify that the operator actually dispatches on the target quantization and shape. A controlled GPU-resident CUDA + HIP comparison would require a working gfx1030 toolchain. [Chunked Gated DeltaNet #30207](https://github.com/ggml-org/llama.cpp/pull/30207) · [Vulkan chunked replay #32721](https://github.com/ggml-org/llama.cpp/pull/32721)
