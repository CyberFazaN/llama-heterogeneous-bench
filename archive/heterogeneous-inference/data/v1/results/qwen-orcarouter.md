# Qwen3.8 27B OrcaRouter · Q4_K_M

Target file `Qwen3.8-27B-Uncensored-Q4_K_M.gguf` (16,810,714,496 bytes).

To find the effective arguments or replay a row, prepend `qwen-orcarouter-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="qwen-orcarouter-0e7aa64e3c4f"></a>`0e7aa64e3c4f` | 32 | f16/f16 | mtp | — | 30:70 | — | 355.0 / 39.7 | 294.5 / 39.4 | 27,852 | 235.7 / 34.5 |
| <a name="qwen-orcarouter-2b71bb86df87"></a>`2b71bb86df87` | 32 | f16/f16 | mtp | cuda | 30:70 | — | 352.8 / 37.3 | 294.7 / 38.9 | 27,852 | 236.7 / 35.9 |
| <a name="qwen-orcarouter-18185f958736"></a>`18185f958736` | 32 | f16/f16 | off | cuda | 30:70 | — | 370.8 / 19.5 | 314.7 / 18.8 | 27,852 | 254.2 / 18.1 |
| <a name="qwen-orcarouter-f7bc19ba3272"></a>`f7bc19ba3272` | 32 | f16/f16 | off | — | 36:64 | — | 376.2 / 18.7 | 323.0 / 18.2 | 27,852 | 262.3 / 17.5 |
| <a name="qwen-orcarouter-35fa10c85aee"></a>`35fa10c85aee` | 64 | f16/f16 | mtp | — | 30:70 | — | 363.4 / 39.6 | 218.3 / 33.5 | 58,982 | 151.0 / 30.7 |
| <a name="qwen-orcarouter-c71b968c0c6d"></a>`c71b968c0c6d` | 64 | f16/f16 | mtp | cuda | 30:70 | — | 363.5 / 37.2 | 218.0 / 35.4 | 58,982 | 150.9 / 28.9 |
| <a name="qwen-orcarouter-1d15cc9e4a65"></a>`1d15cc9e4a65` | 64 | f16/f16 | off | cuda | 30:70 | — | 383.3 / 19.4 | 234.2 / 17.8 | 58,982 | 164.4 / 16.6 |
| <a name="qwen-orcarouter-5d3175d5de85"></a>`5d3175d5de85` | 64 | f16/f16 | off | — | 30:70 | — | 377.7 / 19.4 | 232.7 / 17.9 | 58,982 | 163.1 / 16.5 |
| <a name="qwen-orcarouter-b3ab21d4fbc1"></a>`b3ab21d4fbc1` | 96 | q8_0/q8_0 | mtp | — | 30:70 | — | 363.7 / 41.4 | 164.8 / 28.7 | 90,439 | 104.1 / 24.7 |
| <a name="qwen-orcarouter-e7ac5d1be76a"></a>`e7ac5d1be76a` | 96 | q8_0/q8_0 | mtp | cuda | 28:72 | — | 350.0 / 36.2 | 158.1 / 30.1 | 90,439 | 99.2 / 25.8 |
| <a name="qwen-orcarouter-225b88a28c22"></a>`225b88a28c22` | 96 | q8_0/q8_0 | off | — | 30:70 | — | 380.9 / 19.4 | 176.9 / 17.2 | 90,439 | 113.7 / 15.4 |
| <a name="qwen-orcarouter-4384113a873b"></a>`4384113a873b` | 96 | q8_0/q8_0 | off | cuda | 30:70 | — | 373.3 / 19.4 | 177.2 / 17.1 | 90,439 | 113.7 / 15.4 |
| <a name="qwen-orcarouter-cf0c3a71dee1"></a>`cf0c3a71dee1` | 128 | q8_0/q8_0 | mtp | — | 32:68 | — | 359.8 / 41.0 | 135.6 / 22.5 | 123,207 | 81.4 / 20.5 |
| <a name="qwen-orcarouter-15dcfe266b16"></a>`15dcfe266b16` | 128 | q8_0/q8_0 | off | cuda | 28:72 | — | 369.1 / 19.7 | 139.1 / 16.7 | 123,207 | 83.3 / 14.7 |
| <a name="qwen-orcarouter-bf0104c4fa75"></a>`bf0104c4fa75` | 128 | q8_0/q8_0 | off | — | 30:70 | — | 380.8 / 19.3 | 153.3 / 16.5 | 123,207 | 93.9 / 14.0 |
