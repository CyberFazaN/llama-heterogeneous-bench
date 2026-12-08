# Qwen3.8 27B OrcaRouter · IQ4_XS

Target file `Qwen3.8-27B-Uncensored-IQ4_XS.gguf` (15,309,039,200 bytes).

To find the effective arguments or replay a row, prepend `qwen-orcarouter-iq4-xs-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="qwen-orcarouter-iq4-xs-4dd8d142ca78"></a>`4dd8d142ca78` | 32 | f16/f16 | mtp | — | 20:46 | — | 384.9 / 42.1 | 343.3 / 37.2 | 27,852 | 293.3 / 37.7 |
| <a name="qwen-orcarouter-iq4-xs-e344fed50707"></a>`e344fed50707` | 32 | f16/f16 | mtp | cuda | 20:46 | — | 384.3 / 40.2 | 343.9 / 39.3 | 27,852 | 293.9 / 37.3 |
| <a name="qwen-orcarouter-iq4-xs-29a5ea9e51ff"></a>`29a5ea9e51ff` | 32 | f16/f16 | off | cuda | 20:46 | — | 408.2 / 21.4 | 367.2 / 20.7 | 27,852 | 315.8 / 19.7 |
| <a name="qwen-orcarouter-iq4-xs-3f887420d9c5"></a>`3f887420d9c5` | 32 | f16/f16 | off | — | 36:64 | — | 388.5 / 20.2 | 330.4 / 19.7 | 27,852 | 266.7 / 18.9 |
| <a name="qwen-orcarouter-iq4-xs-2b4c360353d0"></a>`2b4c360353d0` | 64 | f16/f16 | off | cuda | 20:46 | — | 410.9 / 21.4 | 289.9 / 19.1 | 58,982 | 219.1 / 17.7 |
