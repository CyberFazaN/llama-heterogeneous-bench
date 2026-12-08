# Qwen3.8 27B Unsloth · UD-Q4_K_M

Target file `Qwen3.8-27B-UD-Q4_K_M.gguf` (16,564,259,744 bytes).

To find the effective arguments or replay a row, prepend `qwen-unsloth-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="qwen-unsloth-553c5a488293"></a>`553c5a488293` | 32 | f16/f16 | mtp | — | 30:70 | — | 334.8 / 39.3 | 284.3 / 38.7 | 27,852 | 231.4 / 34.7 |
| <a name="qwen-unsloth-dab5c4200734"></a>`dab5c4200734` | 32 | f16/f16 | mtp | cuda | 30:70 | — | 337.4 / 39.2 | 283.2 / 37.4 | 27,852 | 229.1 / 34.6 |
| <a name="qwen-unsloth-04ccd15e519e"></a>`04ccd15e519e` | 32 | f16/f16 | off | — | 36:64 | — | 365.7 / 19.1 | 313.2 / 18.8 | 27,852 | 253.3 / 18.0 |
| <a name="qwen-unsloth-b83a3e6d016e"></a>`b83a3e6d016e` | 32 | f16/f16 | off | cuda | 30:70 | — | 358.6 / 20.2 | 302.0 / 19.7 | 27,852 | 249.4 / 18.7 |
| <a name="qwen-unsloth-6aadce3fdebc"></a>`6aadce3fdebc` | 64 | f16/f16 | mtp | — | 30:70 | — | 344.1 / 38.9 | 211.9 / 34.4 | 58,982 | 148.8 / 27.9 |
| <a name="qwen-unsloth-b7507d3a4296"></a>`b7507d3a4296` | 64 | f16/f16 | mtp | cuda | 30:70 | — | 345.6 / 38.8 | 211.0 / 36.1 | 58,982 | 151.6 / 29.7 |
| <a name="qwen-unsloth-363d268fba1e"></a>`363d268fba1e` | 64 | f16/f16 | off | — | 30:70 | — | 365.2 / 20.1 | 229.4 / 18.2 | 58,982 | 161.1 / 17.0 |
| <a name="qwen-unsloth-ab45009e1090"></a>`ab45009e1090` | 64 | f16/f16 | off | cuda | 30:70 | — | 363.5 / 20.2 | 227.7 / 18.2 | 58,982 | 162.0 / 16.9 |
| <a name="qwen-unsloth-77eef32051d9"></a>`77eef32051d9` | 96 | q8_0/q8_0 | mtp | cuda | 30:70 | — | 350.8 / 37.6 | 162.2 / 30.4 | 90,439 | 102.9 / 23.8 |
| <a name="qwen-unsloth-efc65fbe7134"></a>`efc65fbe7134` | 96 | q8_0/q8_0 | mtp | — | 30:70 | — | 343.4 / 38.3 | 160.6 / 29.7 | 90,439 | 102.8 / 24.4 |
| <a name="qwen-unsloth-08221634be6a"></a>`08221634be6a` | 96 | q8_0/q8_0 | off | — | 30:70 | — | 368.3 / 20.2 | 176.4 / 17.6 | 90,439 | 112.2 / 15.8 |
| <a name="qwen-unsloth-7f798e8b2086"></a>`7f798e8b2086` | 96 | q8_0/q8_0 | off | cuda | 30:70 | — | 371.2 / 20.2 | 176.3 / 17.6 | 90,439 | 111.8 / 15.8 |
| <a name="qwen-unsloth-6234a27099d1"></a>`6234a27099d1` | 128 | q8_0/q8_0 | mtp | — | 34:66 | — | 352.4 / 39.7 | 134.1 / 26.9 | 123,207 | 80.8 / 21.6 |
| <a name="qwen-unsloth-28eba7b71f88"></a>`28eba7b71f88` | 128 | q8_0/q8_0 | off | — | 30:70 | — | 362.4 / 20.2 | 150.4 / 16.9 | 123,207 | 92.7 / 14.6 |
| <a name="qwen-unsloth-69c370a29425"></a>`69c370a29425` | 128 | q8_0/q8_0 | off | cuda | 28:72 | — | 362.4 / 20.4 | 144.1 / 17.2 | 123,207 | 89.2 / 15.1 |
