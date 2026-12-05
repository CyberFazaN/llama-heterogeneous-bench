# Inkling 2 Mini Unbound v3.1 (nokeepai) · Q4_K_M

Target file `Inkling-2-Mini-Unbound-v3.1-Q4_K_M.gguf` (17,782,517,280 bytes).

To find the effective arguments or replay a row, prepend `inkling-unbound-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="inkling-unbound-a3db96c7c399"></a>`a3db96c7c399` | 32 | f16/f16 | off | cuda | 6:43 | — | 387.7 / 40.8 | 369.9 / 39.0 | 27,852 | 347.5 / 37.7 |
| <a name="inkling-unbound-28b33a960625"></a>`28b33a960625` | 64 | f16/f16 | off | cuda | 6:43 | — | 399.0 / 40.1 | 330.6 / 37.0 | 58,982 | 267.9 / 34.2 |
| <a name="inkling-unbound-dcc7575ba9db"></a>`dcc7575ba9db` | 96 | q8_0/q8_0 | off | cuda | 6:43 | — | 390.6 / 40.2 | 282.4 / 36.9 | 90,439 | 219.7 / 34.0 |
| <a name="inkling-unbound-7f81f62f9015"></a>`7f81f62f9015` | 128 | q8_0/q8_0 | off | — | 8:41 | — | 277.0 / 23.3 | 199.8 / 22.1 | 123,207 | 154.1 / 20.6 |
| <a name="inkling-unbound-f1b333546e0c"></a>`f1b333546e0c` | 160 | q8_0/q8_0 | off | — | 7:42 | — | 328.8 / 29.2 | 207.5 / 25.6 | 155,648 | 153.9 / 23.5 |
