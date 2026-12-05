# Qwen3.8 27B RVN (0bserverx) · Q4_K_M

Target file `RVN-Q4_K_M-multilingual-mtp.gguf` (16,998,720,992 bytes).

To find the effective arguments or replay a row, prepend `qwen-rvn-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="qwen-rvn-2c7eed7f9ee6"></a>`2c7eed7f9ee6` | 32 | f16/f16 | mtp | cuda | 30:70 | — | 366.1 / 39.4 | 302.0 / 37.9 | 27,852 | 238.9 / 35.9 |
| <a name="qwen-rvn-f2364975164c"></a>`f2364975164c` | 32 | f16/f16 | mtp | — | 30:70 | — | 362.1 / 36.7 | 302.1 / 38.0 | 27,852 | 236.1 / 34.7 |
| <a name="qwen-rvn-217dffdf6dad"></a>`217dffdf6dad` | 32 | f16/f16 | off | cuda | 30:70 | — | 382.6 / 19.4 | 321.3 / 18.8 | 27,852 | 255.9 / 18.1 |
| <a name="qwen-rvn-307c2c75299a"></a>`307c2c75299a` | 32 | f16/f16 | off | — | 36:64 | — | 381.9 / 18.7 | 324.1 / 18.3 | 27,852 | 264.7 / 17.5 |
| <a name="qwen-rvn-2a2b45c1653c"></a>`2a2b45c1653c` | 64 | f16/f16 | mtp | cuda | 30:70 | — | 360.7 / 39.6 | 221.0 / 33.7 | 58,982 | 155.2 / 31.8 |
| <a name="qwen-rvn-5c24c5dd640c"></a>`5c24c5dd640c` | 64 | f16/f16 | mtp | — | 30:70 | — | 366.8 / 36.8 | 221.4 / 31.3 | 58,982 | 152.7 / 31.5 |
| <a name="qwen-rvn-53a7d668dd00"></a>`53a7d668dd00` | 64 | f16/f16 | off | cuda | 30:70 | — | 384.5 / 19.5 | 237.3 / 17.8 | 58,982 | 167.3 / 16.6 |
| <a name="qwen-rvn-aec01b07eaff"></a>`aec01b07eaff` | 64 | f16/f16 | off | — | 30:70 | — | 379.3 / 19.5 | 237.4 / 17.9 | 58,982 | 164.6 / 16.5 |
| <a name="qwen-rvn-32e396a18efc"></a>`32e396a18efc` | 96 | q8_0/q8_0 | mtp | — | 30:70 | — | 361.6 / 36.9 | 167.7 / 29.0 | 90,439 | 105.8 / 23.6 |
| <a name="qwen-rvn-da58b8c6b13c"></a>`da58b8c6b13c` | 96 | q8_0/q8_0 | mtp | cuda | 30:70 | — | 354.5 / 36.9 | 165.2 / 30.6 | 90,439 | 105.4 / 22.6 |
| <a name="qwen-rvn-38effcbf0282"></a>`38effcbf0282` | 96 | q8_0/q8_0 | off | cuda | 30:70 | — | 384.1 / 19.4 | 177.7 / 17.2 | 90,439 | 114.4 / 15.4 |
| <a name="qwen-rvn-6d640c52db03"></a>`6d640c52db03` | 96 | q8_0/q8_0 | off | — | 30:70 | — | 377.9 / 19.4 | 181.3 / 17.2 | 90,439 | 113.7 / 15.4 |
| <a name="qwen-rvn-66ce06196965"></a>`66ce06196965` | 128 | q8_0/q8_0 | mtp | — | 34:66 | — | 363.8 / 35.2 | 137.5 / 25.5 | 123,207 | 82.4 / 22.1 |
| <a name="qwen-rvn-1e119842de4d"></a>`1e119842de4d` | 128 | q8_0/q8_0 | off | cuda | 28:72 | — | 381.4 / 19.9 | 148.2 / 16.9 | 123,207 | 88.9 / 14.8 |
| <a name="qwen-rvn-d2a8d3a149dc"></a>`d2a8d3a149dc` | 128 | q8_0/q8_0 | off | — | 30:70 | — | 384.6 / 19.4 | 154.5 / 16.5 | 123,207 | 94.7 / 14.0 |
