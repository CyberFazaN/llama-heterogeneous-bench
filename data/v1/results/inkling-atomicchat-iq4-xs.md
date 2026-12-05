# Inkling 2 Mini AtomicChat · AD-IQ4_XS

Target file `Inkling-2-Mini-Uncensored-AD-IQ4_XS.gguf` (15,079,901,152 bytes).

To find the effective arguments or replay a row, prepend `inkling-atomicchat-iq4-xs-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="inkling-atomicchat-iq4-xs-11c7fa46f653"></a>`11c7fa46f653` | 32 | f16/f16 | off | — | 6:43 | — | 471.9 / 45.1 | 431.6 / 41.9 | 27,852 | 392.8 / 39.9 |
| <a name="inkling-atomicchat-iq4-xs-e8e3df41e49b"></a>`e8e3df41e49b` | 32 | f16/f16 | off | cuda | 6:43 | — | 401.0 / 45.5 | 369.2 / 43.9 | 27,852 | 343.4 / 44.2 |
| <a name="inkling-atomicchat-iq4-xs-5c686151a452"></a>`5c686151a452` | 64 | f16/f16 | dspark | cuda | 6:43 | — | 392.8 / 58.4 | 331.3 / 67.4 | 58,982 | 266.3 / 55.5 |
| <a name="inkling-atomicchat-iq4-xs-38c60df9b68a"></a>`38c60df9b68a` | 64 | f16/f16 | off | cuda | 6:43 | — | 400.9 / 46.9 | 332.1 / 39.3 | 58,982 | 275.6 / 36.7 |
| <a name="inkling-atomicchat-iq4-xs-1c3d191aeae0"></a>`1c3d191aeae0` | 96 | q8_0/q8_0 | dspark | cuda | 6:43 | — | 383.3 / 52.1 | 280.7 / 57.3 | 90,439 | 220.6 / 54.0 |
| <a name="inkling-atomicchat-iq4-xs-d7044632c47f"></a>`d7044632c47f` | 96 | q8_0/q8_0 | off | cuda | 6:43 | — | 390.6 / 46.6 | 285.2 / 39.5 | 90,439 | 225.2 / 35.7 |
| <a name="inkling-atomicchat-iq4-xs-09fd7577360f"></a>`09fd7577360f` | 128 | q8_0/q8_0 | off | — | 6:43 | — | 513.6 / 46.6 | 316.9 / 38.1 | 123,207 | 220.7 / 33.4 |
| <a name="inkling-atomicchat-iq4-xs-da5f37b82c1d"></a>`da5f37b82c1d` | 128 | q8_0/q8_0 | off | cuda | 6:43 | — | 391.3 / 48.6 | 263.4 / 37.6 | 123,207 | 188.9 / 33.8 |
| <a name="inkling-atomicchat-iq4-xs-277fbe1412ee"></a>`277fbe1412ee` | 160 | q8_0/q8_0 | dspark | cuda | 6:43 | — | 376.5 / 51.7 | 224.6 / 41.2 | 155,648 | 162.6 / 42.7 |
| <a name="inkling-atomicchat-iq4-xs-83854e8a5a83"></a>`83854e8a5a83` | 160 | q8_0/q8_0 | off | cuda | 6:43 | — | 390.0 / 43.4 | 233.0 / 36.5 | 155,648 | 163.2 / 32.0 |
| <a name="inkling-atomicchat-iq4-xs-d6e47f4bd316"></a>`d6e47f4bd316` | 160 | q8_0/q8_0 | off | — | 6:43 | — | 399.5 / 44.1 | 235.2 / 35.9 | 155,648 | 171.2 / 31.5 |
