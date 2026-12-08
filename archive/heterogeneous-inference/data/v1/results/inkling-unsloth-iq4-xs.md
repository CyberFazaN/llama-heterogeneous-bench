# Inkling 2 Mini Unsloth · UD-IQ4_XS

Target file `Inkling-2-Mini-UD-IQ4_XS.gguf` (15,733,756,512 bytes).

To find the effective arguments or replay a row, prepend `inkling-unsloth-iq4-xs-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="inkling-unsloth-iq4-xs-dad52ea9edb9"></a>`dad52ea9edb9` | 32 | f16/f16 | dspark | cuda | 6:43 | — | 361.1 / 43.5 | 341.0 / 55.8 | 27,852 | 319.8 / 53.7 |
| <a name="inkling-unsloth-iq4-xs-8582555c04df"></a>`8582555c04df` | 32 | f16/f16 | off | cuda | 6:43 | — | 369.4 / 44.8 | 348.6 / 43.2 | 27,852 | 330.0 / 38.4 |
| <a name="inkling-unsloth-iq4-xs-e5d213a7c98b"></a>`e5d213a7c98b` | 64 | f16/f16 | dspark | cuda | 6:43 | — | 360.0 / 43.3 | 312.4 / 54.0 | 58,982 | 254.6 / 47.4 |
| <a name="inkling-unsloth-iq4-xs-9c81c1e8bb15"></a>`9c81c1e8bb15` | 64 | f16/f16 | off | cuda | 6:43 | — | 370.2 / 44.6 | 319.4 / 37.7 | 58,982 | 260.4 / 34.8 |
| <a name="inkling-unsloth-iq4-xs-a837d8118a5b"></a>`a837d8118a5b` | 96 | q8_0/q8_0 | dspark | cuda | 6:43 | — | 360.4 / 53.5 | 268.9 / 48.9 | 90,439 | 210.0 / 42.1 |
| <a name="inkling-unsloth-iq4-xs-cd98efbbd97b"></a>`cd98efbbd97b` | 96 | q8_0/q8_0 | off | cuda | 6:43 | — | 366.6 / 41.2 | 272.7 / 37.5 | 90,439 | 214.1 / 34.6 |
| <a name="inkling-unsloth-iq4-xs-ce8efd21c014"></a>`ce8efd21c014` | 128 | q8_0/q8_0 | dspark | — | 7:42 | — | 309.3 / 44.1 | 224.6 / 38.1 | 123,207 | 173.1 / 37.3 |
| <a name="inkling-unsloth-iq4-xs-d77d2909d466"></a>`d77d2909d466` | 128 | q8_0/q8_0 | dspark | cuda | 6:43 | — | 359.3 / 53.5 | 245.7 / 47.7 | 123,207 | 181.8 / 45.5 |
| <a name="inkling-unsloth-iq4-xs-0d8f5b15bb7c"></a>`0d8f5b15bb7c` | 128 | q8_0/q8_0 | off | cuda | 6:43 | — | 366.5 / 43.7 | 249.0 / 36.1 | 123,207 | 184.0 / 32.5 |
| <a name="inkling-unsloth-iq4-xs-d6ce0f7d0c00"></a>`d6ce0f7d0c00` | 128 | q8_0/q8_0 | off | — | 6:43 | — | 373.3 / 39.9 | 243.9 / 35.5 | 123,207 | 182.9 / 31.9 |
| <a name="inkling-unsloth-iq4-xs-8e1347c0cc34"></a>`8e1347c0cc34` | 160 | q8_0/q8_0 | dspark | — | 7:42 | — | 310.1 / 44.0 | 198.8 / 32.6 | 155,648 | 147.9 / 30.6 |
| <a name="inkling-unsloth-iq4-xs-3ff1d336aada"></a>`3ff1d336aada` | 160 | q8_0/q8_0 | off | cuda | 6:43 | — | 365.9 / 43.4 | 221.8 / 34.9 | 155,648 | 162.4 / 30.8 |
