# Qwen3.8 27B RVN (0bserverx) · IQ4_XS

Target file `RVN-IQ4_XS-multilingual-mtp.gguf` (15,533,827,552 bytes).

To find the effective arguments or replay a row, prepend `qwen-rvn-iq4-xs-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="qwen-rvn-iq4-xs-3204f1a9680d"></a>`3204f1a9680d` | 32 | f16/f16 | mtp | cuda | 20:46 | — | 398.5 / 38.7 | 341.7 / 37.6 | 27,852 | 293.1 / 34.9 |
| <a name="qwen-rvn-iq4-xs-49928e7891e6"></a>`49928e7891e6` | 32 | f16/f16 | mtp | — | 20:46 | — | 390.7 / 37.4 | 337.7 / 37.3 | 27,852 | 292.4 / 33.0 |
| <a name="qwen-rvn-iq4-xs-7f301b98db7e"></a>`7f301b98db7e` | 32 | f16/f16 | off | cuda | 20:46 | — | 417.5 / 21.4 | 362.8 / 20.7 | 27,852 | 314.5 / 19.7 |
| <a name="qwen-rvn-iq4-xs-e8f3c4ae810b"></a>`e8f3c4ae810b` | 32 | f16/f16 | off | — | 36:64 | — | 388.1 / 20.2 | 334.2 / 19.7 | 27,852 | 267.7 / 18.9 |
| <a name="qwen-rvn-iq4-xs-5050409277ac"></a>`5050409277ac` | 64 | f16/f16 | off | cuda | 20:46 | — | 419.0 / 21.4 | 294.9 / 19.2 | 58,982 | 220.4 / 17.7 |
| <a name="qwen-rvn-iq4-xs-705c6a49a75f"></a>`705c6a49a75f` | 64 | f16/f16 | off | — | 20:46 | — | 392.0 / 21.5 | 237.3 / 19.2 | 58,982 | 167.6 / 17.7 |
