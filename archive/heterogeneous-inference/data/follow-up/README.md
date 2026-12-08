# Unified Context Benchmark v1 follow-up

These releases contain 109 complete measured curves and 539 paired PP/TG checkpoints. They extend the [b12933 dataset](../v1/README.md) using the same single-slot measurement protocol on later builds. Each curve comes from one server process. Join each configuration record, checkpoint row and telemetry row on `id`. It includes the build and the original profile ID, plus a receipt-hash suffix when the same profile was measured twice on one build. The model pages give the full replay IDs.

| Model · weight quantization | Build | Curves | Checkpoints | Configuration records | Phase telemetry |
| --- | --- | --- | --- | --- | --- |
| Qwen4-35B-A3B · UD-IQ4_NL | b13013 | 44 | [214](b13013-checkpoints.csv) | [JSONL.gz](b13013-configurations.jsonl.gz) | [CSV.gz](b13013-telemetry.csv.gz) |
| Cyber Tiel Coder 35B-A3B · UD-IQ4_XS | b13013 | 1 | [5](b13013-cyber-tiel-checkpoints.csv) | [JSONL.gz](b13013-cyber-tiel-configurations.jsonl.gz) | [CSV.gz](b13013-cyber-tiel-telemetry.csv.gz) |
| Qwen4-35B-A3B · UD-IQ4_NL | b13058 | 27 | [135](b13058-checkpoints.csv) | [JSONL.gz](b13058-configurations.jsonl.gz) | [CSV.gz](b13058-telemetry.csv.gz) |
| Cyber Tiel Coder 35B-A3B · UD-IQ4_XS | b13058 | 37 | [185](b13058-cyber-tiel-checkpoints.csv) | [JSONL.gz](b13058-cyber-tiel-configurations.jsonl.gz) | [CSV.gz](b13058-cyber-tiel-telemetry.csv.gz) |

[Configuration index](results/README.md) · [Generated cohort summary](results/summary.json) · [Model, workload and engine metadata](metadata.json) · [SHA-256 checksums](SHA256SUMS)

## Checkpoint data

`occupied` is the prefix depth before 512 new text positions and 256 generated tokens. `prompt_ms` and `generation_ms` are native server phase durations. PP and TG use 512 and 256 respectively as numerators. `native_display_tg` preserves the server's 255-token convention. Draft counts are blank when speculation is off. Cumulative prefill counts committed text positions from the text origin or image seed to the checkpoint. Interval prefill starts at the preceding checkpoint and is undefined at Initial. Capacities above 256K repeat the pinned tokenized corpus if needed to reach the final probe, preserving the task cue at every checkpoint.

## Runtime and validation provenance

The configuration records contain effective server arguments with portable device, asset and port placeholders. Asset references resolve to the recorded GGUF basenames, byte sizes and SHA-256 digests in the shared metadata. The two Qwen4 shards must be available together. The model and runtime provenance distinguishes source revision, device placement, loaded shared library digests, workload and measurement tooling. The receipt digest identifies the sealed source; distributed inputs contain numerical evidence and normalized configuration data. The split in `runtime` is a weight ratio, while `placement.layers` records realized device roles in layer order.

For every curve, offline checks verified the sealed source files, exact frozen configuration and command binding, native timings and token counts, canonical checkpoint depths, placement evidence, five-second request spacing, continuous safety observation, zero process swap, the recorded per-GPU floors, and verified process teardown. Vision runs passed image-swap controls; speculative runs registered accepted drafts. An inline check count describes recorded workload controls. Task quality, process-cold recall, and production qualification are separate scopes.

- **`legacy-sampled-floor`** records observed process RSS, system MemAvailable, GPU floors, and residency/swap checks under the original policy. A null active RAM floor indicates no explicit per-run floor field in the source receipt. These rows have no verified cgroup-based host-total bound.
- **`legacy-total-bound`** records a cgroup charge peak and conservative external file and driver/kernel allowances. `host_total_upper_mib` adds those allowances to the peak. The independent MemAvailable floor and sampling margin are recorded separately. Allowances can overcount overlapping charges. The upper bound is distinct from measured mandatory RAM and measured reclaimable cache.

## Phase telemetry

These files contain observed phase aggregates from the source memory and hardware streams. `memory_samples` and `hardware_samples` are independent counts. GPU free memory, Radeon requested-minus-resident memory, available system RAM, process RSS and process swap are extrema of valid samples within each phase. Power, busy percentage and compute clock are sample means. NVIDIA GPU temperature and Radeon edge temperature are sample maxima. PP and TG subphases can have hardware samples without a separate memory window. Empty fields mean unavailable or inapplicable observations. Guard verdicts and overall minimum VRAM in the configuration records have their own sampling and enforcement semantics. Sampled extrema are not instantaneous worst cases.

[Report and findings](../../README.md#follow-up-results) · [Rebuild the outputs or replay a workload](../../docs/reproduce.md)
