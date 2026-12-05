# Inkling 2 Mini AtomicChat · AD-Q4_K (mixed)

Target file `Inkling-2-Mini-Uncensored-AD-Q4_K.gguf` (16,525,559,776 bytes).

To find the effective arguments or replay a row, prepend `inkling-atomicchat-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="inkling-atomicchat-0c059985af29"></a>`0c059985af29` | 32 | f16/f16 | dspark | cuda | 6:43 | — | 392.4 / 63.4 | 368.8 / 57.5 | 27,852 | 341.8 / 68.1 |
| <a name="inkling-atomicchat-320e4729e9d9"></a>`320e4729e9d9` | 32 | f16/f16 | dspark | — | 6:43 | — | 458.9 / 64.1 | 419.1 / 59.5 | 27,852 | 337.8 / 60.9 |
| <a name="inkling-atomicchat-1611219c1bbb"></a>`1611219c1bbb` | 32 | f16/f16 | off | — | 6:43 | — | 465.1 / 41.8 | 427.6 / 44.8 | 27,852 | 376.8 / 41.6 |
| <a name="inkling-atomicchat-cfc5cdf83249"></a>`cfc5cdf83249` | 32 | f16/f16 | off | cuda | 6:43 | — | 398.9 / 43.2 | 376.5 / 42.1 | 27,852 | 352.8 / 41.6 |
| <a name="inkling-atomicchat-86f92404b3e9"></a>`86f92404b3e9` | 64 | f16/f16 | dspark | cuda | 6:43 | — | 392.3 / 63.9 | 334.5 / 65.2 | 58,982 | 264.0 / 57.8 |
| <a name="inkling-atomicchat-2f22cf020630"></a>`2f22cf020630` | 64 | f16/f16 | off | cuda | 6:43 | — | 400.9 / 41.9 | 340.3 / 38.6 | 58,982 | 273.1 / 35.8 |
| <a name="inkling-atomicchat-dd01acf1e454"></a>`dd01acf1e454` | 64 | f16/f16 | off | — | 6:43 | — | 393.4 / 41.9 | 341.9 / 39.7 | 58,982 | 274.5 / 36.6 |
| <a name="inkling-atomicchat-5f36e0c4fbcc"></a>`5f36e0c4fbcc` | 96 | q8_0/q8_0 | dspark | cuda | 6:43 | — | 383.3 / 61.6 | 280.1 / 56.7 | 90,439 | 221.0 / 54.1 |
| <a name="inkling-atomicchat-a6abd2f63b01"></a>`a6abd2f63b01` | 96 | q8_0/q8_0 | off | — | 6:43 | — | 383.8 / 41.9 | 286.0 / 38.2 | 90,439 | 224.6 / 35.0 |
| <a name="inkling-atomicchat-dca1929f5cd5"></a>`dca1929f5cd5` | 96 | q8_0/q8_0 | off | cuda | 6:43 | — | 390.6 / 41.9 | 285.3 / 38.1 | 90,439 | 224.6 / 35.0 |
| <a name="inkling-atomicchat-4151bdc88302"></a>`4151bdc88302` | 128 | q8_0/q8_0 | dspark | cuda | 6:43 | — | 368.2 / 51.6 | 249.3 / 47.4 | 123,207 | 183.8 / 45.3 |
| <a name="inkling-atomicchat-66116384a547"></a>`66116384a547` | 128 | q8_0/q8_0 | off | — | 6:43 | — | 509.9 / 45.4 | 311.7 / 37.2 | 123,207 | 217.7 / 33.0 |
| <a name="inkling-atomicchat-a952818b9a8d"></a>`a952818b9a8d` | 128 | q8_0/q8_0 | off | cuda | 6:43 | — | 390.4 / 41.7 | 262.7 / 36.6 | 123,207 | 192.4 / 33.0 |
| <a name="inkling-atomicchat-c7b5d78f8643"></a>`c7b5d78f8643` | 160 | q8_0/q8_0 | off | — | 6:43 | — | 399.4 / 40.5 | 234.7 / 34.8 | 155,648 | 170.3 / 30.6 |
| <a name="inkling-atomicchat-e41b36307996"></a>`e41b36307996` | 160 | q8_0/q8_0 | off | cuda | 6:43 | — | 389.8 / 41.9 | 232.4 / 35.6 | 155,648 | 168.8 / 31.2 |
| <a name="inkling-atomicchat-273d1da3dcf7"></a>`273d1da3dcf7` | 192 | q8_0/q8_0 | off | — | 8:41 | — | 278.2 / 24.2 | 177.9 / 21.5 | 186,777 | 131.8 / 19.5 |
