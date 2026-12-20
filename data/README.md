# Public data dictionary

[Method](../METHOD.md) · [Backend analysis](../BACKENDS.md) · [Model results](../FINDINGS.md#evidence-map)

Use the first eight hexadecimal characters of `config_id` for joins in this snapshot. The full ID identifies a configuration. `receipt_sha256` identifies the recorded result bytes. The two main JSON arrays contain disjoint IDs. The validator rejects ambiguous prefixes.

| File | Unit and use |
|---|---|
| [full.json](full.json) | One completed full measurement per row, including diagnostic and control runs. Filter on `capacity_eligible` for capacity summaries. |
| [preliminary.json](preliminary.json) | Same structure with one initial point. Reached 8,960 positions including the reply. |
| [checkpoints.csv](checkpoints.csv) | One timed point per full configuration and occupied depth. Uses full IDs. |
| [assets.json](assets.json) | Active GGUF assets indexed by opaque keys. Match the filename, size and available hashes. |
| [workload.json](workload.json) | Benchmark v1 corpus, fixtures and probe specification shared by both builds. |
| [pairs.csv](pairs.csv) | Qwen study design. Reference and candidate are short IDs. Each pair records the number of common depths and whether recorded asset identities match. |
| [matched.csv](matched.csv) | Generated intersection by occupied position. Includes initial-only pairs. Use `status` for full versus preliminary and `ref_evidence` and `new_evidence` for the two classifications. Percentages use 100 × (candidate / reference − 1). |
| [controls.json](controls.json) | Original b13115 speculation and cache controls with phase readings and one rejected Cyber Tiel screen. Six full rows also appear in full.json. Deduplicate by receipt. |
| [screens.json](screens.json) | Selected b13319 HIP admission observations. A passing stage establishes only that stage. Empty ready readings mean startup stopped early. |

## Configuration records

* **Identity.** `model` identifies the release or accessory variant. `family`, `arch` and `quant` describe the target. `assets` includes the active target shards, projector and external drafter where applicable. Some identities have only a 4 MiB header digest. The nokeepai Qwen4 first shard changed on HIP. Its v1.4 digest starts with `08cd862e`, versus `70f3bd90` on Vulkan.
* **Execution.** `build`, `commit`, `artifact_sha256` (nullable) and `kernel` describe runtime provenance. `backend` names the Radeon stack. `devices` maps physical cards to recorded aliases. `env` contains backend-specific settings. The RTX always uses CUDA. Batch, microbatch, threads and load mode are recorded per run.
* **Placement.** `units` is the ordered RTX/Radeon split. `cpu_experts` lists zero-based routed blocks. `pin_output` and `pipeline` describe scheduling. `kv` and `spec.kv` are ordered key/value types. `spec` and `vision` are null if absent. Draft proposal limit is `n_max`. A drafter device indicates a separate model. Projector and draft devices reference physical card keys.
* **Memory.** `allocations` reports native per-device buffer totals in MiB, including KV, model, compute and recurrent state (`rs`). `min_free` is the whole-run device minimum. Ready and work observations are rounded to hundredths. `max_active_gap` measures requested minus resident Radeon memory during work. `max_gtt` records graphics translation table use. Host peak mandatory, reclaimable and total are independent extrema. See [accounting](../METHOD.md#resource-accounting).
* **Measurement.** `context` is allocation and `native_context` is model metadata. In each point, `occupied` precedes 512 new text positions and 256 generated tokens. `generation_end` includes both. Timings are milliseconds and rates are tokens/s. `prefix` reports the committed initial text build after any image seed or the interval from the preceding occupied depth. Compare intervals only with identical boundaries and counts. Aggregate draft acceptance by summing accepted and proposed counts separately.
* **Evidence.** [Classification and eligibility](../METHOD.md#evidence-classes) define `evidence` (qualified, frontier, research, control, diagnostic or preliminary). A qualified profile can serve as a comparison control. The independent Boolean `capacity_eligible` governs maxima. Diagnostic rows include an `evidence_note`. These fields also distinguish records in the checkpoint CSV, which omits the notes.
* **Selection.** Row role `selected` marks the main Qwen comparison sample, `control` a focused test and `additional` other passing observations. The older `alternative` flag marks the original b13115 curated alternatives only. Pair roles are independent. An alternative pairing can reuse a selected run. The comparison index preserves the study's 186 primary, five controlled and 253 alternative pairings. `same_layout` checks split, routed IDs, pin and projector. Compare cache and build separately. Repeated references and related depths are dependent observations.

Run `python3 tools/report.py --check` from the repository root. Edit source data or templates and regenerate with `python3 tools/report.py`. The two Markdown pages with generated sections retain their surrounding prose.
