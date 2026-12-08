# Qwen3.8 27B Unsloth · UD-IQ4_XS

Target file `Qwen3.8-27B-UD-IQ4_XS.gguf` (14,352,911,264 bytes).

To find the effective arguments or replay a row, prepend `qwen-unsloth-iq4-xs-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="qwen-unsloth-iq4-xs-35cb96cecf17"></a>`35cb96cecf17` | 32 | f16/f16 | mtp | cuda | 20:46 | — | 380.9 / 35.2 | 339.1 / 37.6 | 27,852 | 290.1 / 37.7 |
| <a name="qwen-unsloth-iq4-xs-7701aead6d05"></a>`7701aead6d05` | 32 | f16/f16 | mtp | — | 20:46 | — | 392.8 / 39.5 | 337.4 / 37.6 | 27,852 | 285.5 / 33.3 |
| <a name="qwen-unsloth-iq4-xs-b64312c8157a"></a>`b64312c8157a` | 32 | f16/f16 | off | — | 36:64 | — | 380.5 / 21.7 | 321.3 / 20.8 | 27,852 | 261.5 / 19.8 |
| <a name="qwen-unsloth-iq4-xs-f4a9bbe50859"></a>`f4a9bbe50859` | 32 | f16/f16 | off | cuda | 20:46 | — | 414.7 / 22.7 | 364.2 / 21.9 | 27,852 | 310.9 / 20.8 |
| <a name="qwen-unsloth-iq4-xs-1b2bd55c58c1"></a>`1b2bd55c58c1` | 64 | f16/f16 | off | — | 20:46 | — | 383.4 / 22.5 | 233.6 / 20.3 | 58,982 | 164.7 / 18.4 |
| <a name="qwen-unsloth-iq4-xs-97cdcc200d64"></a>`97cdcc200d64` | 64 | f16/f16 | off | cuda | 20:46 | — | 414.1 / 22.7 | 293.7 / 20.2 | 58,982 | 216.8 / 18.4 |
