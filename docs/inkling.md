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

## DSpark

To reproduce the experimental Unsloth B21 configuration, use the 32K F16 mixed text command with `--no-warmup --no-context-shift` and replace `--spec-type none` with:

```bash
--spec-type draft-dspark -md "$DSPARK" -devd "$RADV" -ngld all \
  -ctkd f16 -ctvd f16 --spec-draft-n-max 2
```

Set `DSPARK` to the matched Unsloth `dspark-Inkling-2-Mini-Q8_0.gguf` file. Q8_0 describes the draft weights. Draft KV was F16. At 26,203 positions Unsloth draft off → on yielded 652.58 → 618.62 PP, 36.21 → 50.30 TG, and 46.21 → 46.77 s cold wall. The cached turn fell 2.961 → 2.509 s. The cold run accepted 140/160 drafts and added about 1,056 MiB active Radeon allocation.

At depth 2 the CUDA → Radeon draft placement comparison produced the same code and prose output and reasoning sequences, with code wall dropping 19.60 → 12.25 s. Draft-off comparisons changed the amount of generated reasoning. AtomicChat’s DSpark candidate also changed Unicode handling in a code answer. General profiles keep draft off. The vision/draft tests demonstrated function at 32K with higher cold latency. [Serving samples](../benchmarks/inkling/serving-samples.csv) · [Optimization samples](../benchmarks/inkling/optimization-samples.csv)
