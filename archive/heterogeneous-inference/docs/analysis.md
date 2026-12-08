# Performance across occupied context

## Depth and allocated capacity

The table gives configuration-weighted medians in tok/s. The Quarter population excludes 48 slots where it coincides with Initial. Median changes use the Initial rate of each individual configuration.

| Checkpoint | Configurations | Local PP | Interval PP | Cumulative PP | TG | Local PP change | TG change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial | 191 | 383.84 | — | 551.22 | 43.40 | — | — |
| Quarter | 143 | 315.43 | 421.83 | 443.46 | 43.12 | −21.5% | −7.4% |
| Mid | 191 | 285.23 | 390.34 | 439.35 | 38.41 | −33.5% | −11.8% |
| Three-quarters | 191 | 239.81 | 301.15 | 393.37 | 36.69 | −44.3% | −15.5% |
| Near | 191 | 216.82 | 257.32 | 345.65 | 34.57 | −51.5% | −20.2% |

Near cumulative PP was 37.5% below Initial at the median. Equal weighting of the 14 artifact medians gives −44.0% local PP and −20.2% TG. At Near, interval PP was 1.22× local PP at the median, reflecting a different chunked operation over shorter preceding prefixes. For the 93 text runs, Initial cold PP was 592.89 tok/s at the median, with a median within-run ratio of 1.45× the following local probe. Cumulative PP gives the rate of committed work weighted by evaluation time.

![Near throughput retained by slot capacity](../figures/context-retention.svg)

Each box groups all validated configurations at that slot size, including different models, quantizations, cache types, and feature modes. The sample sizes are shown below the capacity labels. [Configuration index](../data/v1/results/README.md)

At fixed **8,192** occupied positions, 80 larger-slot comparisons with compatible runtime settings gave only **−0.15% local PP** and **−0.06% TG** at the median. The p10–p90 ranges were −0.79% to +1.54% PP and −1.21% to +1.80% TG. Minimum free VRAM over the full run fell by 348 MiB CUDA and 979 MiB Radeon at the median. One AtomicChat IQ4_XS pair lost 10.8% Initial TG and one Inkling 2 Mini OrcaRouter pair gained 16.0% despite identical generated IDs within each pair. The timings establish those individual observations. Replicates would be required to separate capacity effects from device state or timing variability. [Matched comparisons](../data/v1/results/matched-comparisons.csv)

All configurations had lower Near local PP than Initial. Across 716 adjacent transitions, 10 showed an increase in PP and 67 an increase in TG. The PP increases were in 32K Inkling 2 Mini curves between 24,576 and 27,852 positions, ranging from about 0.75% to 3.74%. Slopes between fixed points can vary, and the measurements cannot localize a change in execution behavior between points.

## Speculation and acceptance

Strict comparisons use the same artifact, allocation, workload mode, occupied positions, target K/V, split, batching, projector and CPU routing. Turning on speculative decoding includes its associated draft settings. Outputs can differ under the same decoding workload. The table gives median TG changes versus speculation off.

| Mode | Matched pairs | Initial | Quarter | Mid | Three-quarters | Near |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3.8-27B MTP | 17 (11 Quarter) | +91.6% | +95.6% | +87.4% | +84.6% | +76.8% |
| Cyber Tiel Coder 35B-A3B UD-IQ4_XS MTP | 8 | +15.4% | +18.1% | +2.6% | +0.7% | −5.9% |
| Inkling 2 Mini DSpark | 7 (6 Quarter) | +19.2% | +32.2% | +31.9% | +32.8% | +39.6% |

![Each strict speculation comparison at its measured depths](../figures/speculation.svg)

Each line is one speculation-on/off pair. All use GPU-resident target weights with no CPU expert offload. The table identifies the configurations represented in each panel. The pair CSV gives both configuration IDs and the exact occupied depth at each point. Runtime arguments, projector and draft placement, and cache types are recorded by ID. [Pair data](../data/v1/results/matched-comparisons.csv) · [Runtime metadata](../data/v1/metadata.json)

| Panel | Weight distributions and tested quantizations | Allocated slots, KV, workload |
| --- | --- | --- |
| Qwen3.8-27B MTP | Unsloth UD-Q4_K_M / UD-IQ4_XS, RVN (0bserverx) Q4_K_M / IQ4_XS, OrcaRouter Q4_K_M / IQ4_XS | 32–96K, F16 or Q8_0, text and vision |
| Cyber Tiel Coder 35B-A3B MTP | peculiar-ragdoll MTP distribution, UD-IQ4_XS | 64–256K, F16 or Q8_0, text and vision |
| Inkling 2 Mini DSpark | Unsloth UD-IQ4_XS and AtomicChat AD-IQ4_XS | 32–160K, F16 or Q8_0, vision |


Qwen3.8-27B gained TG at every sampled point in all 17 pairs. Its median local PP cost increased from 5.2% to 7.2%. Five Cyber Tiel pairs changed the sign of their TG advantage at least once. At 256K text the lead was near neutral at 131,072, fell to −15.5% at 196,608, and finished at −9.8% despite roughly 95% Near draft acceptance. Acceptance describes draft yield and leaves target verification time unmeasured.

Five DSpark pairs gained at every point. Two Unsloth IQ4_XS vision pairs started about 1.3 tok/s slower and gained by 16,384 positions. All seven used Radeon drafters, with median Radeon minimum free memory about 1,064 MiB lower than their controls. All seven gained 21.7–51.3% Near TG, with a 0.4–3.4% Near local PP cost.

Nine configurations finished with higher TG than at Initial, and all nine had higher acceptance at Near. The largest observed rise was Inkling 2 Mini Unsloth UD-Q4_K_M DSpark vision `9717ee611f36`, from 42.98 to 56.02 tok/s as acceptance rose from 54.1% to 96.6%. Continuations and proposal counts differed with depth. A sign change establishes a sampled interval where the advantage reversed. It does not locate a precise crossover or guarantee the same outcome on another prompt. [Comparison points and draft counters](../data/v1/results/matched-comparisons.csv)

## Model artifacts and placement

Qwen3.8-27B and Cyber Tiel both combine recurrent and full-attention layers. Cyber Tiel adds routed experts. Inkling 2 Mini’s repeating core uses both full and sliding caches. At exactly 98,304 occupied positions with speculation off, median local PP / TG were 309 / 53.3 for Cyber Tiel (8 observations), 208 / 33.5 for Inkling 2 Mini (13), and 109 / 15.5 for Qwen3.8-27B (6). These are depth-aligned inventory snapshots. The samples differ in precision, split, feature state, and available allocations, so they cannot isolate architecture effects.

Cyber Tiel Coder 35B-A3B UD-IQ4_XS is about 4.31 GiB smaller than Q4_K_XL. The 256K IQ4_XS text and vision configurations with speculation off retain GPU-only weight placement apart from the mapped embedding. The text curve moves from 791.6 local PP / 74.6 TG at Initial to 176.0 / 35.2 at 249,036 positions. Across both quantizations, 28 Cyber Tiel configurations explicitly offload routed-expert weights to CPU. The final inventory has no matched pair that varies only CPU expert overrides. An isolated extra-block change is available in the [remediation archive](../legacy/remediation/README.md).

Only two same-variant weight-quantization contrasts hold the tested runtime settings constant. In 128K and 160K AtomicChat vision with speculation off, AD-IQ4_XS recovered about 364 MiB CUDA and 934–1,008 MiB Radeon minimum free over AD-Q4_K. Near TG rose 2.5–2.9%. Across 96K and above, the standardized inventory uses Q8_0 KV, so attributing depth differences to cache precision would require separate evidence. Use the matched KV data for shorter slots. No throughput comparison measures answer quality.

For 29 strict text/vision pairings, later local text PP and TG changed little at the median. Minimum free VRAM fell by 814 MiB CUDA across 23 CUDA-projector pairs and by 952 MiB Radeon across six Radeon-projector pairs. Image/text composition and generated IDs differed even at identical occupied position counts. The first mixed image request has separate overhead. [Configuration and comparison data](../data/v1/README.md)

## Telemetry and limits of inference

![Paired minimum free VRAM on the two GPUs](../figures/device-headroom.svg)

Each point represents one mixed-GPU configuration. The GPU-resident group includes all tested families. CPU expert offload applies to selected Cyber Tiel Coder 35B-A3B configurations in UD-IQ4_XS or UD-Q4_K_XL. The two Radeon-only runs are outside this figure. [Placement and memory data](../data/v1/metadata.json)

The device minima summarize the full monitored window and can occur at different times. The 512 MiB lines are reference values. Individual guard floors are in the configuration metadata.

Across final curves the median sampled free minima were 1,654 MiB CUDA and 1,874 MiB Radeon. The median Radeon minimum changed from 2,561 MiB during load to 1,874 MiB during the Near build. The corresponding CUDA minima were 1,673 and 1,654 MiB. The Radeon-only F16 Inkling 2 Mini OrcaRouter run reached about 50 tok/s at Near with about 404 MiB minimum Radeon free. Its nearly idle CUDA board follows the device selection.

Phase telemetry shows different power and clock states during ingestion and generation. Bulk builds had typical Radeon power around 243–249 W, versus about 81 W during TG. Counters are board-wide, vendor busy percentages have different definitions, and PP windows often contain only one aligned sample. The release preserves timestamped power and sample coverage. No end-to-end energy result is reported because the board counters omit host and enclosure power and a short window can be weakly sampled. Clock flags and excursions do not isolate throttling, Thunderbolt, scheduler synchronization, or allocation as the cause of a speed change.

One slot, one system, one engine pin and one deterministic fixture bound the conclusions. Individual checkpoint timings generally have no repeated trials. Even stable relative medians do not establish expected best or worst throughput. The profile-weighted figures give more influence to heavily tested artifacts, and the sampled inventory is not representative of the broader model ecosystem. The [telemetry schema](../data/v1/README.md#telemetry) preserves unavailable readings as blank.

## Follow-up comparisons

The b12933 figures and pooled statistics above describe the original release. The follow-up measures two model/quantization combinations and keeps each engine cohort separate.

| Comparison | Observed result | Interpretation |
| --- | --- | --- |
| Qwen4-35B-A3B UD-IQ4_NL, b13013 versus b13058, 256K Q8_0 text, six CPU groups, legacy total bound | 279.39 / 26.12 versus 277.76 / 26.04 PP/TG at 249,036 positions | Close repeat for that workload and layout across recorded environments. |
| Qwen4-35B-A3B UD-IQ4_NL, b13013 versus b13058, 448K Q8_0 text, 14 CPU groups, legacy total bound | 165.13 / 17.57 versus 166.41 / 17.46 at 435,814 | Close repeat at deeper context. CUDA/Radeon free minima were 684 / 549 and 684 / 564 MiB. |
| Cyber Tiel Coder 35B-A3B UD-IQ4_XS, b12933 versus b13013, 64K F16 text | 480.91 / 60.61 versus 486.95 / 61.96 PP/TG at 58,982 positions | Both used GPU-resident routed experts and 27:57 split weights. The b13013 run explicitly used direct I/O. This is a build-and-load-mode comparison. |
| Cyber Tiel Coder 35B-A3B UD-IQ4_XS, b13058, 256K Q8_0 text ± MTP | TG +14.8% at 8,192 and −10.3% at 249,036, relative to speculation off | Same target layout and scheduling, with embedded NextN and draft cache enabled in the MTP arm. |
| Cyber Tiel Coder 35B-A3B UD-IQ4_XS, b13058, 256K F16 versus Q8_0 text, speculation off | 196.84 / 37.83 versus 173.21 / 35.31 at 249,036, with minimum Radeon free of 955 versus 2,479 MiB | Cache precision and layer placement both changed. The F16 layout used 23:61 split weights and Q8_0 used 27:57. |
| Cyber Tiel Coder 35B-A3B UD-IQ4_XS, b13058, 256K F16 text with GPU versus CPU routed experts | 196.84 / 37.83 versus 172.61 / 33.26 at 249,036, with minimum Radeon free of 955 versus 2,025 MiB | The routed layout moved three groups (1,068 MiB) to CPU. The split stayed at 23:61; the scheduling flags also changed. |

Qwen4's largest reported text capacity was 512K on b13013 under the sampled-floor policy. Under the cgroup-based legacy total bound, 448K text reached 435,814 on both later builds. The 320K b13058 vision run reached 311,296 with one seeded image, 11 CPU routed groups, and 640 / 630 MiB minimum CUDA / Radeon free. The same build completed Q8_0 text, vision, MTP and combined Qwen4 curves at several smaller tiers. Those results measure their exact placement and feature combination.

Processor and backend build, cache precision, CPU routing, projector/draft placement and scheduling can all affect throughput. Reports of cross-build differences apply to the observed configurations. The repeated cases above do not establish an engine-wide speedup. Single-run curves have no run-to-run uncertainty estimate. [Exact configurations](../data/follow-up/results/README.md) · [Checkpoint data and policies](../data/follow-up/README.md)

The follow-up omits prefix and admission screens, failed or truncated runs, and scope-limited task or cold-recall diagnostics. One otherwise complete 192K Qwen4 measurement used a revised host accounting policy whose attribution was still unresolved, so it is outside this release.
