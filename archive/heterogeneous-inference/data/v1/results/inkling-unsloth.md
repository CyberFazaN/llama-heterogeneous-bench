# Inkling 2 Mini Unsloth · UD-Q4_K_M (mixed)

Target file `Inkling-2-Mini-UD-Q4_K_M.gguf` (16,610,544,608 bytes).

To find the effective arguments or replay a row, prepend `inkling-unsloth-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="inkling-unsloth-9717ee611f36"></a>`9717ee611f36` | 32 | f16/f16 | dspark | cuda | 6:43 | — | 374.3 / 43.0 | 343.1 / 55.3 | 27,852 | 326.3 / 56.0 |
| <a name="inkling-unsloth-c2069fb21b86"></a>`c2069fb21b86` | 32 | f16/f16 | dspark | — | 6:43 | — | 444.8 / 53.1 | 404.8 / 54.3 | 27,852 | 358.1 / 53.5 |
| <a name="inkling-unsloth-6b61f3cbc049"></a>`6b61f3cbc049` | 32 | f16/f16 | off | cuda | 6:43 | — | 373.8 / 41.7 | 349.1 / 40.2 | 27,852 | 337.5 / 38.8 |
| <a name="inkling-unsloth-f554a070aed1"></a>`f554a070aed1` | 32 | f16/f16 | off | — | 6:43 | — | 456.8 / 41.3 | 422.9 / 41.4 | 27,852 | 366.2 / 39.5 |
| <a name="inkling-unsloth-61e12e80f687"></a>`61e12e80f687` | 64 | f16/f16 | dspark | cuda | 6:43 | — | 364.5 / 46.5 | 315.0 / 55.9 | 58,982 | 256.7 / 45.6 |
| <a name="inkling-unsloth-46c491f850d9"></a>`46c491f850d9` | 64 | f16/f16 | off | cuda | 6:43 | — | 382.4 / 42.7 | 327.4 / 37.2 | 58,982 | 263.6 / 34.4 |
| <a name="inkling-unsloth-65e5fe0c28c7"></a>`65e5fe0c28c7` | 64 | f16/f16 | off | — | 6:43 | — | 376.4 / 41.7 | 320.4 / 37.9 | 58,982 | 262.6 / 34.4 |
| <a name="inkling-unsloth-1bfd71b5ee23"></a>`1bfd71b5ee23` | 96 | q8_0/q8_0 | dspark | cuda | 6:43 | — | 364.9 / 39.1 | 268.1 / 47.2 | 90,439 | 214.3 / 42.4 |
| <a name="inkling-unsloth-b657167352ad"></a>`b657167352ad` | 96 | q8_0/q8_0 | off | — | 6:43 | — | 366.7 / 40.7 | 277.1 / 36.8 | 90,439 | 215.6 / 33.9 |
| <a name="inkling-unsloth-fb4657f849bb"></a>`fb4657f849bb` | 96 | q8_0/q8_0 | off | cuda | 6:43 | — | 372.0 / 40.6 | 272.9 / 37.0 | 90,439 | 217.6 / 34.2 |
| <a name="inkling-unsloth-61cc45f7ac54"></a>`61cc45f7ac54` | 128 | q8_0/q8_0 | off | — | 6:43 | — | 365.4 / 40.4 | 250.3 / 35.6 | 123,207 | 182.6 / 32.0 |
| <a name="inkling-unsloth-a884402c10a5"></a>`a884402c10a5` | 128 | q8_0/q8_0 | off | cuda | 6:43 | — | 370.8 / 42.9 | 254.6 / 35.8 | 123,207 | 187.4 / 32.4 |
| <a name="inkling-unsloth-b196126e59ba"></a>`b196126e59ba` | 192 | q8_0/q8_0 | off | — | 8:41 | — | 266.2 / 23.9 | 172.8 / 21.3 | 186,777 | 127.6 / 19.4 |
