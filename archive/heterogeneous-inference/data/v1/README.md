# Unified Context Benchmark v1 data

The b12933 release contains 191 configurations and 907 pairs. Join on `profile_id`; add `checkpoint` for one measured pair. The identifier consists of a model-artifact key and a configuration fingerprint suffix. Five placements have new IDs. Two retests retain their original IDs. [Historical mapping](../../legacy/remediation/mapping.json)

| File | Granularity |
| --- | --- |
| [metadata.json](metadata.json) | One configuration entry with effective options, model artifacts and environment references. |
| [checkpoints.csv](checkpoints.csv) | One paired PP/TG measurement per configuration and occupied checkpoint. |
| [request-timings.jsonl](request-timings.jsonl) | Native requests and committed build operations per configuration. |
| [timing-audit.csv](timing-audit.csv) | Native displayed TG and generated-token identity hash per pair. |
| [cache-repair.csv](cache-repair.csv), [vision-seeds.csv](vision-seeds.csv) | Untimed-with-respect-to-PP cache repair and separate mixed seed receipts. |
| [results](results/README.md) | Generated configuration tables, cohort statistics and compatible comparisons. |
| [telemetry.tar.gz](telemetry.tar.gz), [hardware-phases.csv.gz](hardware-phases.csv.gz), [hardware.csv.gz](hardware.csv.gz), [phase-headroom.csv](phase-headroom.csv) | Raw telemetry and phase views. See below. |

CSV blanks and JSON nulls denote unavailable or inapplicable values. A blank draft metric on a speculation-off row differs from zero accepted drafts. An absent optional sensor column or phase row indicates unavailable coverage. Timing and summary tables preserve measured precision. Every published configuration passed the applicable checks. Historical failures retain their separate status and partial receipts.

For later build and model cohorts, see the [follow-up dataset](../follow-up/README.md).

## Configuration metadata

- `method`, `schema_version` and `units` identify the protocol and unit system. `workload` gives the upstream corpus revision, file and assembled-corpus hashes, shuffle seed, cue and image fixture hashes.
- `models` keys are artifact IDs. Entries record display name, quantization, native position limit and target, projector and drafter assets where applicable. Asset records give GGUF basename, byte size and any confirmed file hash. [Model sources](../../docs/reproduce.md#model-sources)
- `environments` describes OS, kernel, architecture, CPU, OS-visible RAM (KiB), PCI vendor/product IDs, kernel drivers, NVIDIA driver and benchmark binary hash. `environment_sha256`, `workload_sha256`, `configuration_sha256` and `tooling_id` preserve source provenance fingerprints. The environment and configuration fingerprints were computed before public path and identifier normalization.
- `profiles` entries identify the model, engine version, native architecture, validation status, source cohort (`baseline` or `remediation`), and minimum slot reserve (positions). `multimodal_seed` contains occupied positions, fixture hash, request ID, mixed PP class and optional suffix text.
- `runtime` records allocated positions, device roles, split weights in device order, batch and microbatch limits, speculation mode, projector device (`vision`), K and V formats, draft K/V formats, depth, probability threshold and device, plus placement/queue flags. Where a V type is absent it follows its corresponding K type. Optional booleans are false when absent. CPU fields record exact selected expert layers, tensor names and estimated expert weights in MiB. `load_mode` is the explicit mode where present.
- `argv` preserves effective server flags, substituting paths, the port and machine-local GPU ordinals. `environment_overrides` gives the recorded locale, CUDA ordering and enabled Vulkan overrides. Empty `gaps` describes final coverage.
- `minimum_free_mib` records accepted per-device sampled minima. `active_swap_kib` and `active_radeon_gap_mib` are validation maxima. `resources` adds unrounded sampled device minima (`raw_cuda`, `raw_amd`), device floors, minimum available RAM and maximum process RSS (GiB), sampled load swap (KiB), and memory sample count. Guard checks use each device’s floor and optional `min_ram_gib`.

## Checkpoints and request evidence

- `allocated`, `occupied`, `after_probe` and `generation_end` are slot positions. `occupancy_percent` divides occupied by allocated. `checkpoint` takes `initial`, `quarter`, `mid`, `three_quarters` or `near`.
- `reused`, `local_new` and `generated` count reused prefix positions, new probe positions and continuation tokens. `prompt_ms` and `generation_ms` are server phase times in milliseconds. `local_pp` and `tg` use the new counts divided by corresponding seconds.
- `draft_proposed` and `draft_accepted` are native draft token counters. `acceptance` is their ratio. `native_display_tg` applies the 255-token convention, while the public `tg` applies 256. `generated_sha256` compares token ID sequences without publishing responses.
- `interval_start` and `cumulative_origin` are starting occupied positions. Each `*_new`, `*_ms` and `*_pp` gives committed positions, measured PP milliseconds and resulting rate. `cold_pp` belongs only to text Initial buildup.
- Native requests preserve elapsed wall seconds, server timings, evaluated position counts, truncation status, stop reason and cache/media event count. `build_operations` contains ordered operation IDs, reused count, start/end positions, new counts and prompt milliseconds. `vision_prefix_sha256` maps rendered text depths to hashes for exact prefix checks.
- Cache repair records request ID, replay positions, PP milliseconds, restore events and wall seconds. Vision seed records contain occupied positions, wall and server prompt milliseconds, logged slice-encode duration/count where available, and separate image-embedding decode milliseconds. These encode fields depend on engine logging. A missing measurement cannot be inferred by subtracting it from wall time.

## Telemetry

The compressed tar contains one directory per configuration. Extract a single configuration with `tar -xzf data/v1/telemetry.tar.gz cyber-tiel-iq4-xs-eaaa7fac82e6`, or list members with `tar -tzf`. There are three CSVs per configuration.

| Stream | Fields and alignment |
| --- | --- |
| `hardware.csv` | General sampling at about 1 Hz with relative `monotonic_ns` and optional relative `nvidia_sensor_monotonic_ns`. Names ending in `_pct`, `_c`, `_w`, `_mhz`, `_kib`, `_mib` and `_j` encode percent, Celsius, watts, MHz, KiB, MiB and joules. CPU policy frequency columns are per cpufreq policy. CPU package temperature and energy are sysfs readings. Swap in/out are cumulative system page counters. NVIDIA clock limit masks are hexadecimal. |
| `memory.csv` | Faster guard samples at relative seconds from the memory sampler’s start. Includes board VRAM and Radeon GTT, process RSS and high-water mark, process swap, available host RAM, NVIDIA PCIe generation/width, and DRM requested/resident VRAM and GTT for the server process. Compare requested minus resident within the same sample. |
| `request-windows.csv` | Phase and start/end nanoseconds relative to the first general hardware sample. Join to hardware timestamps. Local requests contain both PP and TG. |

Both archive and derived views use `gpu_cuda_` and `gpu_amd_` labels instead of device addresses. Board VRAM free is measured directly for NVIDIA and calculated from total minus used for Radeon. NVIDIA NVML busy represents activity over its vendor sampling window. Radeon busy and memory busy are amdgpu device counters. Neither measures cross-vendor computational efficiency. Board power omits the processor and enclosure overhead. Temperature channels include NVIDIA GPU and Radeon edge/hotspot/memory where supported. System swap occupancy can predate the run even when process swap stays zero.

- `hardware-phases.csv.gz` preserves phase summaries based on recorded hardware row timing and phase labels. `samples` is phase row count, `n` is number of valid field readings, `sampled_span_s` is their time span, and min/mean/max/p95 are in the named sensor’s units.
- `hardware.csv.gz` is the audit’s aligned phase view. It uses NVIDIA’s own sensor timestamp when splitting PP/TG windows. Columns are phase, sensor, valid count, sampled seconds, low/high/arithmetic mean, time-weighted value when supported, and nonzero count and hexadecimal mask counts where applicable. Audited split windows conservatively use native PP and TG durations inside the request window.
- `phase-headroom.csv` summarizes safety samples and free VRAM minima (MiB) by request or phase. Sparse short windows may have a single reading or no sensor coverage. Treat the raw traces and summaries as sampled observations.

## Generated analysis

`results/matched-comparisons.csv` holds compatible pairs at identical occupied position counts. `a` is the baseline and `b` the comparison. Capacity comparisons order smaller first, speculation compares off first, vision compares text first, and weight comparisons order larger file first. `changed` lists differing normalized runtime fields including guard metadata. Percentage fields are `100 × (b/a − 1)`, `tg_delta` is tok/s, and VRAM deltas are MiB. Points can recur across pairs. [Checkpoint statistics](results/checkpoint-statistics.csv), [speculation curves](results/speculation-curves.csv) and the [JSON summary](results/summary.json) report medians, coverage, and observed sign-reversal intervals.

[Methodology](../../docs/methodology.md) · [Analysis](../../docs/analysis.md) · [Rebuild the outputs](../../docs/reproduce.md)
