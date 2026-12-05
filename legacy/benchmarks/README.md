# Benchmark data

The CSVs contain numeric observations and selected research settings. Evidence labels identify original runs. Paths, request bodies, response text and raw driver logs were omitted.

| File | Contents |
| --- | --- |
| [Qwen profiles](qwen/profiles.csv), [Inkling profiles](inkling/profiles.csv) | 75 measured model, context and feature combinations. Split weights follow device order. A blank split denotes one GPU. Context is allocated positions. |
| [Qwen serving timings](qwen/serving-samples.csv), [Inkling serving timings](inkling/serving-samples.csv) | Per-metric observations extracted from original timing records. PP and TG can refer to separate requests. Join with profiles by model and evidence label. |
| [Inkling DSpark timings](inkling/dspark-samples.csv) | Per-request timing counters and memory summaries for the populated comparisons and the AtomicChat 128K text allocation screen. `completed` indicates successful workload checks; residency and reserve are separate criteria. |
| [Engine comparison timings](engine-comparisons.csv) | Selected matched per-request measurements, memory counters and load probes, with exact engine revisions. A `residency_gap` arm produced timings but failed the residency check. Load failures have blank rates. |
| [Qwen optimization timings](qwen/optimization-samples.csv), [Inkling optimization timings](inkling/optimization-samples.csv) | Selected controlled and diagnostic observations. Rows labeled diagnostic or failed belong outside serving comparisons. |
| [Qwen assets](qwen/assets.csv), [Inkling assets](inkling/assets.csv) | Target and projector filenames and exact byte counts. |
| [Qwen memory samples](qwen/memory-samples.csv), [Inkling memory samples](inkling/memory-samples.csv) | Selected raw numeric telemetry with relative time, phase, free NVIDIA VRAM, Radeon VRAM and GTT, process swap and Radeon residency counters. |
| [Transfer timings](transfers.csv) | Sample count, median and p95 in microseconds, and median decimal GB/s by copy path and transfer size. |

`occupied_positions` describes workload depth. `prompt_evaluations` is newly evaluated prompt tokens. `cached_positions` is the reported reused count. `output_evaluations` can include hidden reasoning. Rates are tokens/s and engine durations are milliseconds. TTFT and wall times are seconds. Blank fields are unavailable or inapplicable. Optimization peak counters are MiB. They can include setup or draft allocations, and aggregate GTT does not identify a buffer.

The [methodology](../docs/methodology.md) explains the workload controls. The [Qwen](../docs/qwen.md), [Inkling](../docs/inkling.md) and [optimization](../docs/optimization-findings.md) reports map the relevant comparisons to settings and explain comparability limits.

The DSpark and engine CSVs retain the original server timing precision. Add `prompt_tokens` (new evaluations) and `cached_tokens` to obtain occupied positions. Free and peak memory are per server run. Active gap measures sampled Radeon requested minus resident VRAM during requests. In the Inkling profile matrix, a DSpark row places the sidecar on Radeon. A blank cell indicates an unavailable or inapplicable field. The B01/B21 DSpark pair is in the older Inkling optimization data. See the [engine report](../docs/engine-comparison.md) for paired conditions and limitations.
