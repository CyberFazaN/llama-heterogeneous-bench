# Cyber Tiel Coder 35B-A3B · UD-Q4_K_XL

Target file `Cyber-Tiel-Coder-35B-A3B-MTP-UD-Q4_K_XL.gguf` (22,749,880,640 bytes).

To find the effective arguments or replay a row, prepend `cyber-tiel-q4-k-xl-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="cyber-tiel-q4-k-xl-3adda2f592cf"></a>`3adda2f592cf` | 32 | f16/f16 | mtp | — | 25:59 | — | 768.4 / 98.1 | 671.4 / 98.6 | 27,852 | 588.9 / 88.9 |
| <a name="cyber-tiel-q4-k-xl-7a19ee2ce57c"></a>`7a19ee2ce57c` | 32 | f16/f16 | mtp | amd | 25:59 | 13 | 605.0 / 83.0 | 530.7 / 79.7 | 27,852 | 466.6 / 78.5 |
| <a name="cyber-tiel-q4-k-xl-eb5dc9734948"></a>`eb5dc9734948` | 32 | f16/f16 | off | amd | 25:59 | — | 824.7 / 77.3 | 725.4 / 74.5 | 27,852 | 638.6 / 70.0 |
| <a name="cyber-tiel-q4-k-xl-ff0ebaa5c09b"></a>`ff0ebaa5c09b` | 32 | f16/f16 | off | — | 23:61 | — | 816.0 / 76.9 | 720.4 / 73.9 | 27,852 | 637.3 / 70.7 |
| <a name="cyber-tiel-q4-k-xl-3ba1a64a3d2c"></a>`3ba1a64a3d2c` | 64 | f16/f16 | mtp | amd | 29:55 | 0, 1, 2, 3 | 461.3 / 77.8 | 388.2 / 72.1 | 58,982 | 314.5 / 67.9 |
| <a name="cyber-tiel-q4-k-xl-ca67b120c39d"></a>`ca67b120c39d` | 64 | f16/f16 | mtp | — | 27:57 | 0, 1 | 590.4 / 86.4 | 461.5 / 80.7 | 58,982 | 355.4 / 74.0 |
| <a name="cyber-tiel-q4-k-xl-578b6d7ed9e2"></a>`578b6d7ed9e2` | 64 | f16/f16 | off | — | 25:59 | — | 828.7 / 76.6 | 617.7 / 69.7 | 58,982 | 485.6 / 61.7 |
| <a name="cyber-tiel-q4-k-xl-eb00a7875670"></a>`eb00a7875670` | 64 | f16/f16 | off | amd | 27:57 | 0, 1 | 639.9 / 73.2 | 498.2 / 65.4 | 58,982 | 390.6 / 58.9 |
| <a name="cyber-tiel-q4-k-xl-00078ee4125e"></a>`00078ee4125e` | 96 | q8_0/q8_0 | mtp | — | 23:61 | 12, 13 | 514.9 / 83.1 | 335.0 / 63.5 | 90,439 | 249.7 / 52.6 |
| <a name="cyber-tiel-q4-k-xl-6f3cfcc2f4d8"></a>`6f3cfcc2f4d8` | 96 | q8_0/q8_0 | mtp | amd | 29:55 | 0, 1, 2 | 470.6 / 73.9 | 313.1 / 60.1 | 90,439 | 249.7 / 46.3 |
| <a name="cyber-tiel-q4-k-xl-3c49a8b8167a"></a>`3c49a8b8167a` | 96 | q8_0/q8_0 | off | amd | 27:57 | 0, 1 | 555.2 / 71.7 | 367.4 / 60.1 | 90,439 | 291.4 / 51.9 |
| <a name="cyber-tiel-q4-k-xl-ac6b0fcc0fbb"></a>`ac6b0fcc0fbb` | 96 | q8_0/q8_0 | off | — | 23:61 | 12 | 620.5 / 70.6 | 394.6 / 57.6 | 90,439 | 285.0 / 50.7 |
| <a name="cyber-tiel-q4-k-xl-0c9adb80cbfe"></a>`0c9adb80cbfe` | 128 | q8_0/q8_0 | mtp | — | 27:57 | 0, 1, 13, 14 | 425.4 / 79.8 | 275.7 / 52.5 | 123,207 | 189.3 / 40.4 |
| <a name="cyber-tiel-q4-k-xl-b09816db6ea1"></a>`b09816db6ea1` | 128 | q8_0/q8_0 | mtp | amd | 27:57 | 0, 1, 13, 14, 15, 16 | 358.5 / 71.2 | 250.1 / 48.6 | 123,207 | 173.4 / 38.8 |
| <a name="cyber-tiel-q4-k-xl-166489d58429"></a>`166489d58429` | 128 | q8_0/q8_0 | off | amd | 29:55 | 0, 1, 2 | 496.8 / 70.0 | 353.0 / 55.3 | 123,207 | 235.6 / 44.9 |
| <a name="cyber-tiel-q4-k-xl-3fb56a597631"></a>`3fb56a597631` | 128 | q8_0/q8_0 | off | — | 25:59 | 0 | 627.7 / 71.8 | 383.3 / 57.4 | 123,207 | 258.6 / 48.0 |
| <a name="cyber-tiel-q4-k-xl-9aacd3e08da2"></a>`9aacd3e08da2` | 160 | q8_0/q8_0 | mtp | — | 29:55 | 11, 12, 13, 14 | 451.6 / 71.5 | 260.8 / 51.8 | 155,648 | 181.5 / 34.1 |
| <a name="cyber-tiel-q4-k-xl-b7b1fbddb0b7"></a>`b7b1fbddb0b7` | 160 | q8_0/q8_0 | mtp | amd | 31:53 | 0, 1, 2, 3, 4, 5, 16 | 332.8 / 66.1 | 211.9 / 41.5 | 155,648 | 157.7 / 33.0 |
| <a name="cyber-tiel-q4-k-xl-65e46c8711bb"></a>`65e46c8711bb` | 160 | q8_0/q8_0 | off | amd | 21:63 | 11, 12, 13, 14, 15 | 420.9 / 59.4 | 229.7 / 46.2 | 155,648 | 169.3 / 37.7 |
| <a name="cyber-tiel-q4-k-xl-a4d71e62a54e"></a>`a4d71e62a54e` | 160 | q8_0/q8_0 | off | — | 27:57 | 0, 1, 2, 3 | 440.4 / 67.6 | 275.3 / 50.4 | 155,648 | 194.8 / 40.2 |
| <a name="cyber-tiel-q4-k-xl-4a00aa5449b2"></a>`4a00aa5449b2` | 192 | q8_0/q8_0 | mtp | amd | 31:53 | 1, 2, 3, 4, 5, 16, 17 | 339.7 / 65.2 | 198.9 / 40.2 | 186,777 | 142.9 / 28.9 |
| <a name="cyber-tiel-q4-k-xl-cbe9c5158e35"></a>`cbe9c5158e35` | 192 | q8_0/q8_0 | mtp | — | 21:63 | 11, 12, 13, 14, 15, 16 | 351.6 / 65.5 | 181.5 / 48.5 | 186,777 | 135.3 / 37.1 |
| <a name="cyber-tiel-q4-k-xl-116f5dd7b0e2"></a>`116f5dd7b0e2` | 192 | q8_0/q8_0 | off | amd | 27:57 | 0, 1, 2, 3, 14, 15 | 374.5 / 60.6 | 228.3 / 43.3 | 186,777 | 162.7 / 35.3 |
| <a name="cyber-tiel-q4-k-xl-2612ae5f1b7e"></a>`2612ae5f1b7e` | 192 | q8_0/q8_0 | off | — | 25:59 | 0, 1, 2, 13, 14 | 396.2 / 62.3 | 224.2 / 45.8 | 186,777 | 162.3 / 36.3 |
| <a name="cyber-tiel-q4-k-xl-cc5de6f0dff1"></a>`cc5de6f0dff1` | 224 | q8_0/q8_0 | mtp | amd | 31:53 | 0, 1, 2, 3, 4, 5, 6, 16, 17, 18 | 278.6 / 60.6 | 158.2 / 33.1 | 217,907 | 120.4 / 23.8 |
| <a name="cyber-tiel-q4-k-xl-eb0404885646"></a>`eb0404885646` | 224 | q8_0/q8_0 | mtp | — | 23:61 | 0, 1, 12, 13, 14, 15, 16, 17 | 305.9 / 65.3 | 161.8 / 40.7 | 217,907 | 119.2 / 26.7 |
| <a name="cyber-tiel-q4-k-xl-0e6a0f6206f2"></a>`0e6a0f6206f2` | 224 | q8_0/q8_0 | off | amd | 29:55 | 0, 1, 2, 3, 4, 5, 15, 16 | 321.4 / 56.6 | 176.3 / 39.8 | 217,907 | 133.8 / 32.3 |
| <a name="cyber-tiel-q4-k-xl-bacb07f8e20f"></a>`bacb07f8e20f` | 224 | q8_0/q8_0 | off | — | 27:57 | 0, 1, 2, 3, 4, 14 | 361.6 / 60.1 | 192.3 / 42.5 | 217,907 | 142.4 / 33.7 |
| <a name="cyber-tiel-q4-k-xl-1625e68f83a7"></a>`1625e68f83a7` | 256 | q8_0/q8_0 | mtp | — | 23:61 | 1, 12, 13, 14, 15, 16, 17, 18 | 309.2 / 61.4 | 160.2 / 36.9 | 249,036 | 112.5 / 26.1 |
| <a name="cyber-tiel-q4-k-xl-3f8308e9fa0e"></a>`3f8308e9fa0e` | 256 | q8_0/q8_0 | mtp | cuda | 25:59 | 0, 1, 2, 3, 4, 5, 13, 14, 15, 16, 17, 18 | 243.6 / 57.5 | 138.3 / 35.6 | 249,036 | 103.6 / 24.3 |
| <a name="cyber-tiel-q4-k-xl-5802c29580ff"></a>`5802c29580ff` | 256 | q8_0/q8_0 | off | — | 23:61 | 1, 2, 12, 13, 14, 15 | 372.6 / 57.8 | 196.0 / 38.4 | 249,036 | 136.3 / 30.4 |
| <a name="cyber-tiel-q4-k-xl-b161e57a5c9a"></a>`b161e57a5c9a` | 256 | q8_0/q8_0 | off | amd | 29:55 | 0, 1, 2, 3, 4, 5, 15, 16, 17 | 301.4 / 53.4 | 165.8 / 37.0 | 249,036 | 123.9 / 29.4 |
