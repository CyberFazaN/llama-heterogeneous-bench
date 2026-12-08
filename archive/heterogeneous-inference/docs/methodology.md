# Unified Context Benchmark v1

The benchmark uses a single reserved server slot, fixed effective runtime options, a seeded text corpus, and native server timing counters. Allocated capacity is the slot limit. Occupancy counts the positions already populated **before** the local PP probe, including special tokens and image positions where applicable. TG begins 512 positions later.

## Checkpoints

| Allocation (K = 1,024) | Initial | Quarter | Mid | Three-quarters | Near default | Actual Near |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 32K | 8,192 | merged | 16,384 | 24,576 | 85% | 27,852 |
| 64K | 8,192 | 16,384 | 32,768 | 49,152 | 90% | 58,982 |
| 96K | 8,192 | 24,576 | 49,152 | 73,728 | 92% | 90,439 |
| 128K | 8,192 | 32,768 | 65,536 | 98,304 | 94% | 123,207 |
| 160K | 8,192 | 40,960 | 81,920 | 122,880 | 95% | 155,648 |
| 192K | 8,192 | 49,152 | 98,304 | 147,456 | 95% | 186,777 |
| 224K | 8,192 | 57,344 | 114,688 | 172,032 | 95% | 217,907 |
| 256K | 8,192 | 65,536 | 131,072 | 196,608 | 95% | 249,036 |

Near is the smaller of the rounded-down percentage target and capacity minus reserve. The reserve is the greater of 4,096 positions and the probe plus continuation and any additional overhead outside the measured prefix. The released curves all used a 4,096-position reserve. The actual unoccupied tail can be larger. An admissible Near must be deeper than Three-quarters. At 32K, Initial also serves as Quarter.

## Context construction and timing

1. Reconstruct the corpus from eight files at the pinned upstream revision. Split each file into 80-line chunks, shuffle with seed 731 and join with two newlines. Pre-tokenize with the target tokenizer and put the same task cue at the end of each probe. The metadata records file and corpus hashes.
2. Build the prefix to an exact checkpoint with a zero-continuation request. The server may sample one token for logits. Its generation time is outside PP. At each subsequent checkpoint, extend the same slot prefix. Verify reuse and the newly evaluated count from native timings.
3. At each checkpoint send a 512-position text suffix followed by a 256-token continuation in the same request. Require `cache_n` to equal the checkpoint, `prompt_n` to equal 512, and exactly 256 returned IDs with a limit stop and no truncation or context shift. Use temperature 0, seed 731 and EOS suppression for the paired workload. All 907 pairs meet the same length contract.
4. Commit the probe text to the canonical prefix and discard the generated branch. Repair the cached prefix in a separate request before the next expansion. All 716 such repairs replayed four positions. Server log windows separate restore/media events from timed buildup and probes. A restore, recomputation or new media encode contaminates the affected measurement.

| Metric | Numerator and timer |
| --- | --- |
| Local PP | 512 newly processed text positions divided by the probe's `prompt_ms` in seconds. |
| Interval PP | Committed new positions divided by summed PP time between two checkpoints. Includes the previous probe once and the subsequent bulk expansion. Initial has no interval. |
| Cumulative incremental PP | Total committed new positions divided by total committed PP time from origin through the checkpoint. The origin is zero in text runs and the end of the mixed seed in vision runs. |
| Cold PP | Initial zero-reuse text buildup only. Available for 93 text runs. Historical deep cold rates are archived separately. |
| TG | 256 returned tokens divided by `predicted_ms` in seconds. The native displayed rate uses **255** over the same timer in all 907 pairs. The benchmark rate is 0.392% higher. Relative comparisons are unchanged when conventions are applied consistently. |
| Draft acceptance | Accepted drafts divided by proposed drafts. Empty on speculation-off rows or when no denominator exists. |

Rate timers exclude HTTP, cooldowns and discarded branch work. The native timing is a generation-phase measurement. Time to first token and session wall time are separate metrics.

## Vision

Vision runs load the validated projector and begin with a fixed synthetic image. The Inkling server path needs the trailing text `Reference material:` after the media marker to obtain logits with the pinned projector. Preserve that text in every later prefix. Tokenize and verify stable exact text cuts for media requests. Mixed seed timing includes media work and is reported separately. Local probes perform new text work while reusing the image prefix. Two opposite-color image controls and a text reset verify that the enabled features respond correctly.

## Resource and correctness gates

Serialize runs and leave at least five seconds between independent trials after teardown. The workload also cools down between timed requests. Verify target, draft, projector, KV and recurrent placement before accepting timings. Maintain device-specific sampled VRAM floors, preferring 512 MiB and using 400 MiB or selected documented 300 MiB floors. Check available host RAM against the recorded requirement, exact CPU expert overrides where applicable, zero sampled process swap, and zero active Radeon requested-minus-resident VRAM gap. Require both the full Near pair and the feature controls.

The workload captures general telemetry at about 1 Hz with faster safety sampling. Guards can terminate a run before a requested operation finishes. A guard hit identifies a detected resource threshold crossing, while a complete curve identifies measured operation with the configured reserve. These outcomes do not establish a hard runtime context limit or isolate the source of a transient memory event. See the [telemetry schema](../data/v1/README.md#telemetry) and [resolved placement cases](../legacy/remediation/README.md).

## Follow-up scope

Later-engine curves retain the v1 single-slot checkpoint protocol. For 320K through 512K, the final occupied checkpoint is 95% of allocation, rounded down, subject to the 4,096-position tail reserve. When a tokenized corpus is too short for the final probe above 256K, the workload repeats its pinned token stream and inserts the same fixed cue at each probe boundary. This measures a controlled synthetic workload at depth.

Each follow-up measurement has one sealed source and one realized runtime. Its legacy sampled-floor or legacy cgroup total-bound policy accompanies the measured values. Both require the recorded GPU, residency, swap and lifecycle checks. The policies differ in the host attribution they support. Successful reset, image controls and accepted drafts establish feature operation within the measured workload. Production qualification, broader task performance and cold-start behavior require independent evidence. [Follow-up data and resource definitions](../data/follow-up/README.md)
