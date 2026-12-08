# Inkling 2 Mini OrcaRouter · Mix-16G (4.82 bpw)

Target file `Inkling-2-Mini-abliterated-Mix-16G.gguf` (15,721,831,424 bytes).

To find the effective arguments or replay a row, prepend `inkling-orcarouter-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="inkling-orcarouter-603595e7c95e"></a>`603595e7c95e` | 32 | f16/f16 | off | — | Radeon | — | 349.9 / 53.5 | 341.8 / 52.5 | 27,852 | 318.6 / 50.0 |
| <a name="inkling-orcarouter-9b586410e3cb"></a>`9b586410e3cb` | 32 | f16/f16 | off | — | 6:43 | — | 452.3 / 49.6 | 415.1 / 41.2 | 27,852 | 366.7 / 40.0 |
| <a name="inkling-orcarouter-da3ea768331e"></a>`da3ea768331e` | 32 | q8_0/q8_0 | off | — | Radeon | — | 357.4 / 54.8 | 348.0 / 53.7 | 27,852 | 318.9 / 52.3 |
| <a name="inkling-orcarouter-e34b351c4c3b"></a>`e34b351c4c3b` | 64 | f16/f16 | off | — | 6:43 | — | 366.6 / 49.1 | 320.0 / 41.6 | 58,982 | 266.0 / 38.8 |
| <a name="inkling-orcarouter-5c4d1baae355"></a>`5c4d1baae355` | 96 | q8_0/q8_0 | off | — | 6:43 | — | 367.9 / 42.3 | 273.8 / 38.4 | 90,439 | 216.7 / 35.2 |
| <a name="inkling-orcarouter-2dfcebca5dbe"></a>`2dfcebca5dbe` | 128 | q8_0/q8_0 | off | — | 6:43 | — | 362.9 / 49.1 | 246.2 / 37.3 | 123,207 | 185.4 / 33.1 |
| <a name="inkling-orcarouter-556d636a9672"></a>`556d636a9672` | 160 | q8_0/q8_0 | off | — | 6:43 | — | 375.4 / 41.8 | 223.8 / 35.0 | 155,648 | 163.4 / 30.8 |
| <a name="inkling-orcarouter-c990640012ec"></a>`c990640012ec` | 192 | q8_0/q8_0 | off | — | 7:42 | — | 313.7 / 30.3 | 190.6 / 26.4 | 186,777 | 139.2 / 23.3 |
