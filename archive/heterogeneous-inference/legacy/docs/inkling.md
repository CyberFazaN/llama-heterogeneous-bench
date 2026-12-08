# Inkling 2 Mini

These three GGUF v3 targets use `inkling2_loop`, with 24 physical blocks and 48 visits. The repeated visits introduce dependencies between weights and per-visit global KV, sliding-window KV and recurrent state. At CUDA-first 6:43, the repeated core stays on Radeon and the scheduler reported three graph splits on the reference run.

| Variant | Target | Target bytes | Auxiliary assets |
| --- | --- | ---: | --- |
| [Unsloth](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF) | `Inkling-2-Mini-UD-Q4_K_M.gguf` | 16,610,544,608 | BF16 inkling2v projector, Q8_0 DSpark |
| [AtomicChat](https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF) | `Inkling-2-Mini-Uncensored-AD-Q4_K.gguf` | 16,525,559,776 | BF16 inkling2v projector, Q8_0 DSpark |
| [OrcaRouter](https://huggingface.co/orcarouter/Inkling-2-Mini-abliterated-GGUF) | `Inkling-2-Mini-abliterated-Mix-16G.gguf` | 15,721,831,424 | Text-only tested package |

## Runtime profiles

Start from [the base command](methodology.md) and use the exact [context and feature row](../benchmarks/inkling/profiles.csv).

- **Mixed text:** 6:43 at all tested capacities. Use 1024/256 for 32K text on each target and on AtomicChat 128K text. Other long mixed profiles use 512/128. Increasing both batch knobs improved 32K cold TTFT from 62.49 → 49.76 s for Unsloth, 58.61 → 48.01 s for AtomicChat, and 59.41 → 47.95 s for OrcaRouter. OrcaRouter TG fell from 45.54 to 41.47.
- **Vision:** Use the matched BF16 projector and replace `--no-mmproj` with `--mmproj "$PROJECTOR" --mmproj-device "$CUDA"`. At 128K Q8_0 the one-image requests occupied 105,011 positions, with 319.47 PP / 33.95 TG for Unsloth and 329.95 / 34.97 for AtomicChat. Short image answers limit interpretation of TG.
- **Radeon-only OrcaRouter:** Set `-dev "$RADV" -sm none`, omit `-ts`, and use 32K Q8_0 with 512/128. The equal-KV mixed control and single-GPU run both evaluated 26,203 prompt positions and 170 output tokens. TG rose 43.64 → 51.73 tok/s and cold TTFT rose 61.67 → 63.47 s. The single-GPU run had 865 MiB sampled headroom. The F16 attempt fell below the 512 MiB reserve floor.

A historical 10:39 split crossed the repeated core. In the 4,085-token graphics-queue diagnostic it raised graph splits from 3 to 163 and dropped PP from 484 to 290 tok/s. The output lengths differ. An AMD-first layout with 24 state-owner mismatches gave 483 graph splits, consistent with repeated cross-backend transfers. These are counts of scheduler splits, without transfer volume attribution.

## DSpark compatibility and settings

Upstream b12881 qualifies nine opt-in DSpark profiles. Both matched sidecars use the modern three-layer `dflash` layout with explicit `markov_w2` and an unpadded `markov_w1`. The older Unsloth file can share the same basename and uses a different head layout. Verify the digest.

| Target | Q8_0 sidecar bytes | SHA-256 |
| --- | ---: | --- |
| [Unsloth Mainline_Support](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/tree/main/Mainline_Support) | 503,889,952 | `3da00cf7c31bbe5662b3c0d373ecf782d74d32ef43990acc158ce60c2add72e0` |
| [AtomicChat](https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF/tree/main) | 503,857,696 | `f51f32d3fb4dca9ca2f094e447b80741caac0a3445ec02af02a8cc3c86e45992` |

No matched drafter was verified for OrcaRouter Mix-16G. Q8_0 describes the sidecar projection weights. Use F16 target and draft K/V at 32K and 64K, and Q8_0 for both at 96K and 128K.

| Target | Depth | Text | Vision |
| --- | ---: | --- | --- |
| Unsloth | 2 | 32K F16 | 32K/64K F16, 96K Q8_0 |
| AtomicChat | 3 | 32K F16 | 32K/64K F16, 96K/128K Q8_0 |

Start from the [upstream server command](methodology.md). Use 6:43 CUDA:Radeon for the target, 1024/256 batch for 32K text or 512/128 for vision, and the matching projector on CUDA. Add `--no-warmup --no-context-shift` for the DSpark rows. Replace `--spec-type none` with these arguments, setting `DSPARK`, `KV` and `DEPTH` from the matched row.

```bash
--spec-type draft-dspark -md "$DSPARK" -devd "$RADV" -ngld all \
  -ctkd "$KV" -ctvd "$KV" --spec-draft-n-max "$DEPTH"
```

All reported target and draft layers were offloaded in the qualified runs. `-devd` selects where the draft weights load. The draft graph also reuses target embedding and output tensors. The evaluated path used default greedy draft sampling and `--spec-draft-p-min 0`, since neither sidecar has a confidence head. Confirm draft initialization in server logs and accepted proposals in timings. [Pinned DSpark documentation](https://github.com/ggml-org/llama.cpp/blob/779b413a673d8c05b3be7c7108bf5d5e45841f9b/docs/speculative.md) · [Pinned draft graph](https://github.com/ggml-org/llama.cpp/blob/779b413a673d8c05b3be7c7108bf5d5e45841f9b/src/models/dflash.cpp)

## Populated DSpark results

Draft off → on within each model and workload. The Unsloth text row is the earlier B01/B21 continuation cohort. AtomicChat text repeats the recall prompt for its cached result. All vision pairs passed the contrasting-image check. Some pairs generated different numbers of reasoning tokens.

| Model and mode | K/V | Positions | PP (tok/s) | TG (tok/s) | Cold wall (s) | Accepted / offered | Radeon free with draft (MiB) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Unsloth 32K text | F16 | 26,203 | 652.58 → 618.62 | 36.21 → 50.30 | 46.21 → 46.77 | 140/160 | 1,660 |
| Unsloth 32K vision | F16 | 26,417 | 467.01 → 441.72 | 40.08 → 50.48 | 61.22 → 63.51 | 115/140 | 2,229 |
| Unsloth 64K vision | F16 | 52,631 | 425.63 → 400.43 | 34.80 → 46.18 | 130.82 → 136.86 | 150/194 | 1,111 |
| Unsloth 96K vision | Q8_0 | 78,846 | 361.24 → 341.47 | 34.28 → 42.51 | 225.48 → 235.56 | 121/146 | 991 |
| AtomicChat 32K text | F16 | 26,148 | 709.36 → 661.73 | 37.48 → 58.11 | 42.82 → 43.54 | 164/204 | 1,981 |
| AtomicChat 32K vision | F16 | 26,417 | 492.75 → 464.52 | 40.02 → 63.16 | 63.67 → 62.66 | 254/327 | 2,550 |
| AtomicChat 64K vision | F16 | 52,631 | 443.42 → 418.39 | 35.69 → 54.16 | 129.72 → 133.04 | 266/369 | 1,432 |
| AtomicChat 96K vision | Q8_0 | 78,846 | 376.43 → 355.46 | 35.25 → 47.30 | 219.80 → 229.98 | 261/363 | 1,284 |
| AtomicChat 128K vision | Q8_0 | 105,060 | 338.99 → 320.61 | 33.54 → 47.67 | 317.95 → 333.37 | 182/249 | 730 |

The cached text turn fell from **2.961 to 2.509 s** for Unsloth and **6.552 to 4.241 s** for AtomicChat. The populated cold text turns were slightly slower with drafts. Most populated image turns were also slower because prefill dominated, despite higher TG. Keep draft off as the general cold-latency default. The opt-in rows are useful for decode-heavy or cached turns when Radeon has headroom. AtomicChat's 128K vision run fell to 730 MiB free and the tested profile used a 16,134 MiB preflight floor for free Radeon VRAM measured by the driver. [DSpark samples](../benchmarks/inkling/dspark-samples.csv) · [Earlier optimization samples](../benchmarks/inkling/optimization-samples.csv)

### Boundaries

- **64K text:** The populated F16 draft runs had 371–378 MiB active Radeon requested-minus-resident gaps. Switching both caches to Q8_0 still left 393–401 MiB gaps, including gaps in the matched draft-off controls.
- **96K and 128K text:** Populated Unsloth draft runs fell below the 512 MiB reserve, reaching 448 and 487 MiB. AtomicChat 96K had a 678 MiB gap. In the 128K AtomicChat short test at 4,030 occupied positions both draft depths showed about 888 MiB of gap. Resident process GTT increased from about 472 to 1,365 MiB and cold wall went from 9.45 s to about 188 s. The 128K vision profile uses 512/128 and passed with no observed gap.
- **Unsloth 128K vision:** Short tests completed at both depths, while the populated depth-2 run fell to 403 MiB free. Populated depth 3 remains unqualified.

Earlier CUDA and Radeon depth-2 drafts produced identical code and prose output and reasoning sequences. Moving the drafter to Radeon reduced code wall from 19.60 to 12.25 s. Comparisons against draft-off sometimes changed the generated reasoning length, and one earlier AtomicChat code fixture changed Unicode handling. The successful recall and image probes establish compatibility for those workloads.
