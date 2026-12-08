# Heterogeneous LLM Inference Research

This repository studies practical local LLM inference with llama.cpp across NVIDIA CUDA and AMD Vulkan/RADV GPUs. The next phase will start with the context capacity a workload needs and measure the throughput and memory trade-offs of reaching it.

Experiments will prioritize fully GPU-resident inference where feasible, measure how KV-cache precision affects usable capacity, and choose GPU placement according to model architecture. For suitable conventional mixture-of-experts models, selective CPU expert offload will be evaluated as another way to reach larger contexts. Reproducible benchmarks and hardware telemetry will document the resulting trade-offs between occupied context, prompt processing, generation speed, and resource headroom.

## Historical research

The [historical research archive](archive/heterogeneous-inference/README.md) contains the completed mixed-vendor benchmark phase. It includes the full report, measured performance curves, runtime settings, hardware telemetry, and tools to regenerate the analysis or replay the workload. The archive includes 300 complete Unified Context Benchmark v1 curves, 1,446 paired performance measurements, and allocations up to 512K positions. It remains a reference for how context depth, placement, quantization, and speculative decoding affected the tested configurations.

[License](LICENSE)
