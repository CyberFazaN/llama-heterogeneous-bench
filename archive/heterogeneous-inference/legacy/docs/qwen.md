# Qwen3.8 27B

These GGUFs combine attention and Gated DeltaNet layers. Allocate attention KV and recurrent state separately in the memory budget. Embedded next-token prediction adds draft KV and working buffers. A vision projector is a separate model asset with its own device allocation.

| Variant | Target | Target bytes | Matching projector |
| --- | --- | ---: | --- |
| [Unsloth](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF) | `Qwen3.8-27B-UD-Q4_K_M.gguf` | 16,564,259,744 | `mmproj-BF16.gguf` |
| [RVN](https://huggingface.co/0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF) | `RVN-Q4_K_M-multilingual-mtp.gguf` | 16,998,720,992 | `mmproj-Qwen3.8-27B-Q8_0.gguf` |
| [OrcaRouter](https://huggingface.co/orcarouter/Qwen3.8-27B-Uncensored-GGUF) | `Qwen3.8-27B-Uncensored-Q4_K_M.gguf` | 16,810,714,496 | `mmproj-Qwen3.8-27B-Uncensored-f16.gguf` |

At 32K F16 and 30:70, the matched KV buffers were 640 MiB on CUDA and 1,408 MiB on Radeon. RVN’s projector loaded about 600 MiB of weights versus 888 MiB for the other two. Target allocations also differed. The color-grounding probes establish feature operation on these fixtures. Image quality across projector precisions remains unmeasured.

## Cold placement

At 32K F16 with 512/256 batch, moving from 30:70 to 36:64 improved Unsloth’s 26,214-position recall median TTFT from 54.09 to 49.43 s. Three independent runs per split returned identical greedy recall tokens. A separate equal-budget analysis run took 62.48 → 58.28 s, with decode falling from 19.04 to 18.24 tok/s. Both analysis arms hit the output cap.

| Paired b12881 analysis | PP at 30:70 → 36:64 | TG | TTFT (s) | Wall (s) |
| --- | ---: | ---: | ---: | ---: |
| RVN, C02 → C01 | 526.65 → 580.05 | 18.23 → 17.69 | 49.78 → 45.20 | 56.47 → 52.32 |
| OrcaRouter, C03 → C04 | 525.09 → 575.67 | 18.33 → 17.80 | 49.93 → 45.54 | 56.58 → 52.40 |

Each derivative pair used identical input at 26,214 positions. RVN generated 123 versus 127 evaluations. OrcaRouter generated 123 in each arm. The 36:64 setting shifted roughly 990 MiB of active allocation to CUDA, leaving a sampled 1,371 MiB CUDA free. A more aggressive 40:60 screen left only 706 MiB. [Optimization timings](../benchmarks/qwen/optimization-samples.csv)

## Feature and context settings

Use [the base command](methodology.md) and the [per-mode matrix](../benchmarks/qwen/profiles.csv). For feature runs, add `--jinja`, use the row’s context and split, and reproduce the row’s K/V and batch on both cards.

- **MTP:** Replace `--spec-type none` with `--spec-type draft-mtp --spec-draft-n-max 2 -ctkd f16 -ctvd f16` at 32K/64K. Use the row’s draft KV at longer capacities. The target’s embedded head supplies the draft. No external draft file is needed.
- **Vision:** Replace `--no-mmproj` with `--mmproj "$PROJECTOR" --mmproj-device "$CUDA" --image-min-tokens 1024 --image-max-tokens 1280 --mtmd-batch-max-tokens 1280`. Keep the matched projector and use request-specific thinking controls. Use the corresponding row when combining vision and MTP.
- **96K:** Use Q8_0 and microbatch 128. A b12866 Unsloth run at microbatch 256 emitted repeated characters despite free VRAM. All four modes passed later at 128. The cause was unresolved. At 96K OrcaRouter combined, shifting from 30:70 to 28:72 raised minimum per-device reserve from 538 to 954 MiB, with about 20 s more cold TTFT.
- **128K:** Text used Q8_0 at 30:70. Feature rows generally shift toward Radeon for projector space or toward CUDA for draft headroom. The published matrix validates each feature separately at 128K.

At 128K plain text, the original cold probes used eight output evaluations. The approximately 14.6–15.0 tok/s loaded decode figures come from the separate cached continuation. A cached suffix with 104,597 reused positions and 267 new evaluations produced first content in about 2.66–2.72 s. [Serving samples](../benchmarks/qwen/serving-samples.csv)

A short benign code edit at 32K capacity showed byte-identical MTP on/off outputs and approximately 2.2–2.3× TG across the three variants. A later Python fixture found a missing import at MTP depths 1, 2 and 3. Speculative verification can shift near-tied rankings, and acceptance varies with the task. [Optimization findings](optimization-findings.md)

## Engine controls

The matched engine study used a separate deterministic recall fixture on the Unsloth GGUF. Both alternate builds were comparable to upstream on populated 32K text. In the 96K InkWeave pair, upstream served correct output but failed the newer residency screen. The rates above retain their original revision and workload scope. [Engine comparison](engine-comparison.md#qwen38-27b-unsloth-ud-q4_k_m)
