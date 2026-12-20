# Qwen3.8-27B

Completed full measurements. Rates are local PP / TG in tokens/s at 75% and near capacity. Depth precedes the final 512 + 256 pair. A star marks a separately measured alternative.

Cuts and minimum free MiB use RTX / Radeon order. CPU lists routed block IDs. Host is peak mandatory MiB. KV is key/value. Selected denotes the Qwen comparison sample. Additional includes independent alternatives. Control marks focused tests. Only rows marked ✓ enter the [capacity selection](../METHOD.md#evidence-classes). [Method and file keys](../METHOD.md) · [Findings](../FINDINGS.md)

## qwen-orcarouter · Q4_K_M

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 79b9269f | HIP b13319 | selected | qualified ✓ | MTP | f16/f16 | 100,096 | 22:44 | – | – | 727/598 | 4063 | 249.13 / 29.22 | 92,088 | 228.08 / 31.27 |
| 9e9f4385 | HIP b13319 | selected | qualified ✓ | MTP | f16/q8_0 | 108,032 | 23:43 | – | – | 619/1247 | 4080 | 236.78 / 27.67 | 99,389 | 214.41 / 21.97 |
| c6708e61 | Vulkan b13115 | selected | qualified ✓ | MTP | f16/f16 | 109,824 | 22:44 | – | – | 544/481 | 3905 | 164.83 / 27.63 | 101,038 | 140.86 / 25.75 |
| b1fc877b | Vulkan b13115 | selected | qualified ✓ | MTP | f16/q8_0 | 137,216 | 21:45 | – | – | 586/484 | 3938 | 149.13 / 24.44 | 128,983 | 125.61 / 18.84 |
| 35a8f59b | HIP b13319 | additional | qualified ✓ | MTP | q8_0/q8_0 | 153,088 | 21:45 | – | – | 699/1229 | 4138 | 202.80 / 22.95 | 143,902 | 178.71 / 21.11 |
| 6f61fed9 | HIP b13319 | selected | qualified ✓ | MTP | q8_0/q8_0 | 164,608 | 21:45 | – | – | 533/939 | 4197 | 193.44 / 23.65 | 156,377 | 169.46 / 20.54 |
| 249ea38b | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/f16 | 80,128 | 19:47 | – | rtx4060 | 901/590 | 4484 | 264.71 / 29.39 | 72,115 | 245.57 / 30.46 |
| 929f7618 | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/f16 | 90,624 | 23:43 | – | rx6900xt | 680/475 | 4141 | 186.06 / 29.91 | 81,561 | 163.97 / 28.57 |
| 3400ede2 | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 115,712 | 19:47 | – | rtx4060 | 556/472 | 4406 | 160.05 / 23.55 | 106,455 | 138.78 / 21.28 |
| d0804a06 | HIP b13319 | selected | qualified ✓ | MTP+vision | q8_0/q8_0 | 135,680 | 23:43 | – | rx6900xt | 497/706 | 4486 | 217.66 / 22.46 | 127,539 | 192.47 / 22.44 |
| d29d2e68 | HIP b13319 | selected | qualified ✓ | text | f16/f16 | 114,688 | 21:45 | – | – | 655/508 | 3899 | 246.55 / 15.45 | 105,512 | 224.89 / 14.69 |
| 193f23d0 | Vulkan b13115 | selected | qualified ✓ | text | f16/f16 | 122,112 | 21:45 | – | – | 516/478 | 3719 | 165.56 / 15.17 | 112,343 | 140.54 / 14.34 |
| d40bf528 | HIP b13319 | selected | qualified ✓ | text | f16/q8_0 | 141,568 | 21:45 | – | – | 503/510 | 3900 | 218.46 / 14.66 | 133,073 | 192.99 / 13.71 |
| 5d2998f7 | Vulkan b13115 | selected | qualified ✓ | text | f16/q8_0 | 153,088 | 20:46 | – | – | 524/471 | 3747 | 150.14 / 13.95 | 143,902 | 124.76 / 12.73 |
| ccc123a0 | HIP b13319 | selected | qualified ✓ | text | q8_0/q8_0 | 180,992 | 20:46 | – | – | 505/1072 | 3965 | 194.24 / 12.98 | 171,942 | 168.01 / 11.80 |
| 4e427fcc | HIP b13319 | selected | qualified ✓ | vision | f16/f16 | 93,184 | 23:43 | – | rx6900xt | 621/476 | 4188 | 275.04 / 15.96 | 83,865 | 252.08 / 15.36 |
| a42318f5 | Vulkan b13115 | selected | qualified ✓ | vision | f16/f16 | 102,912 | 19:47 | – | rtx4060 | 556/472 | 4150 | 177.94 / 16.09 | 94,679 | 152.19 / 15.17 |
| 747669ef | HIP b13319 | selected | qualified ✓ | vision | f16/q8_0 | 119,552 | 19:47 | – | rtx4060 | 497/498 | 4351 | 229.61 / 15.64 | 109,987 | 206.63 / 14.76 |
| 6cc67aa4 | Vulkan b13115 | selected | qualified ✓ | vision | f16/q8_0 | 128,512 | 18:48 | – | rtx4060 | 592/467 | 4173 | 160.96 / 14.71 | 118,231 | 138.23 / 14.04 |
| 96de6143 | HIP b13319 | selected | qualified ✓ | vision | q8_0/q8_0 | 154,880 | 18:48 | – | rtx4060 | 471/920 | 4364 | 205.94 / 14.07 | 145,587 | 181.82 / 13.02 |

## qwen-orcarouter-iq4-xs · IQ4_XS

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 13ed8bc2 | HIP b13319 | selected | qualified ✓ | MTP | f16/f16 | 125,952 | 23:43 | – | – | 503/484 | 4096 | 248.96 / 32.36 | 115,875 | 221.36 / 28.38 |
| e1538320 | Vulkan b13115 | selected | qualified ✓ | MTP | f16/f16 | 128,256 | 22:44 | – | – | 676/507 | 3891 | 148.52 / 26.98 | 117,995 | 123.32 / 24.68 |
| 1a88c7af | HIP b13319 | selected | qualified ✓ | MTP | f16/q8_0 | 139,264 | 23:43 | – | – | 615/807 | 4124 | 229.34 / 25.26 | 130,908 | 201.71 / 23.23 |
| 549c6463 | Vulkan b13115 | selected | qualified ✓ | MTP | f16/q8_0 | 161,280 | 21:45 | – | – | 664/510 | 3926 | 133.64 / 21.68 | 151,603 | 109.05 / 20.35 |
| 759c049a | HIP b13319 | selected | qualified ✓ | MTP | q8_0/q8_0 | 184,320 | 22:44 | – | – | 529/1544 | 4186 | 198.50 / 23.14 | 175,104 | 170.11 / 19.73 |
| b65aebe9 | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/f16 | 94,720 | 23:43 | – | rx6900xt | 1121/538 | 4361 | 287.37 / 34.18 | 85,248 | 262.83 / 32.69 |
| 86e29d0a | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/f16 | 105,472 | 23:43 | – | rx6900xt | 920/632 | 4155 | 170.27 / 29.57 | 97,034 | 147.41 / 28.71 |
| 30123ce2 | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 106,752 | 20:46 | – | rtx4060 | 617/1541 | 4490 | 262.13 / 26.68 | 98,211 | 236.50 / 25.03 |
| af4581fb | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 135,424 | 19:47 | – | rtx4060 | 730/635 | 4399 | 144.56 / 22.41 | 127,298 | 120.38 / 23.27 |
| d7a90d48 | HIP b13319 | additional | qualified ✓ | MTP+vision | q8_0/q8_0 | 158,976 | 23:43 | – | rx6900xt | 693/976 | 4512 | 217.37 / 23.05 | 149,437 | 188.84 / 22.10 |
| 3cc0437f | HIP b13319 | selected | qualified ✓ | MTP+vision | q8_0/q8_0 | 170,240 | 23:43 | – | rx6900xt | 529/688 | 4564 | 208.19 / 21.92 | 161,728 | 178.69 / 20.58 |
| 0c606306 | HIP b13319 | selected | qualified ✓ | text | f16/f16 | 134,912 | 21:45 | – | – | 745/502 | 3874 | 251.91 / 15.80 | 126,817 | 220.73 / 14.76 |
| 04d2c248 | Vulkan b13115 | selected | qualified ✓ | text | f16/f16 | 141,568 | 21:45 | – | – | 622/504 | 3693 | 149.58 / 15.49 | 133,073 | 123.11 / 14.46 |
| 04cef170 | HIP b13319 | selected | qualified ✓ | text | f16/q8_0 | 166,656 | 21:45 | – | – | 563/498 | 3909 | 217.79 / 14.84 | 158,323 | 187.93 / 13.67 |
| badff411 | Vulkan b13115 | selected | qualified ✓ | text | f16/q8_0 | 178,432 | 20:46 | – | – | 578/502 | 3746 | 134.12 / 14.01 | 169,510 | 108.55 / 12.54 |
| bf06e824 | HIP b13319 | selected | qualified ✓ | text | q8_0/q8_0 | 212,736 | 20:46 | – | – | 535/1210 | 3950 | 188.55 / 12.79 | 202,099 | 162.06 / 11.45 |
| ff4c86f6 | HIP b13319 | selected | qualified ✓ | vision | f16/f16 | 110,848 | 23:43 | – | rx6900xt | 805/536 | 4137 | 283.35 / 16.44 | 101,980 | 253.04 / 15.58 |
| 71fc5351 | Vulkan b13115 | selected | qualified ✓ | vision | f16/f16 | 118,528 | 19:47 | – | rtx4060 | 760/640 | 4154 | 161.90 / 16.69 | 109,045 | 137.31 / 15.79 |
| 98f590ee | HIP b13319 | additional | qualified ✓ | vision | f16/q8_0 | 131,072 | 19:47 | – | rtx4060 | 791/964 | 4258 | 242.46 / 16.37 | 123,207 | 212.01 / 15.19 |
| 3dc5fa23 | HIP b13319 | selected | qualified ✓ | vision | f16/q8_0 | 143,104 | 19:47 | – | rtx4060 | 619/506 | 4327 | 231.30 / 15.93 | 134,517 | 201.58 / 14.73 |
| 678ee5ef | Vulkan b13115 | selected | qualified ✓ | vision | f16/q8_0 | 148,736 | 18:48 | – | rtx4060 | 756/644 | 4170 | 146.22 / 14.55 | 139,811 | 120.45 / 13.98 |
| cdddc3f9 | HIP b13319 | additional | qualified ✓ | vision | q8_0/q8_0 | 172,800 | 18:48 | – | rtx4060 | 697/1380 | 4309 | 210.52 / 14.22 | 164,160 | 180.85 / 13.04 |
| 474f95bf | HIP b13319 | selected | qualified ✓ | vision | q8_0/q8_0 | 188,416 | 18:48 | – | rtx4060 | 505/988 | 4373 | 199.75 / 13.84 | 178,995 | 170.82 / 12.55 |

## qwen-rvn · Q4_K_M

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 470d0753 | HIP b13319 | selected | qualified ✓ | MTP | f16/f16 | 99,328 | 23:43 | – | – | 497/705 | 4067 | 252.33 / 30.12 | 91,381 | 229.51 / 29.55 |
| 016c4cad | Vulkan b13115 | selected | qualified ✓ | MTP | f16/f16 | 102,400 | 22:44 | – | – | 692/654 | 3900 | 173.23 / 28.08 | 94,208 | 149.04 / 26.89 |
| a4cbfa86 | HIP b13319 | selected | qualified ✓ | MTP | f16/q8_0 | 108,032 | 23:43 | – | – | 619/1066 | 4089 | 238.76 / 25.21 | 99,389 | 215.09 / 25.26 |
| b5edd832 | Vulkan b13115 | selected | qualified ✓ | MTP | f16/q8_0 | 132,352 | 21:45 | – | – | 668/481 | 3945 | 152.93 / 20.95 | 124,410 | 129.78 / 22.01 |
| 8a0acb67 | HIP b13319 | selected | qualified ✓ | MTP | q8_0/q8_0 | 152,320 | 22:44 | – | – | 499/1276 | 4144 | 202.54 / 21.44 | 143,180 | 180.19 / 22.26 |
| 1d5cd735 | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/f16 | 83,456 | 23:43 | – | rx6900xt | 811/536 | 4363 | 270.89 / 29.75 | 75,110 | 252.38 / 31.37 |
| 41044b82 | HIP b13319 | additional | qualified ✓ | MTP+vision | f16/q8_0 | 89,600 | 20:46 | – | rtx4060 | 711/1142 | 4406 | 253.79 / 26.43 | 80,640 | 234.70 / 25.50 |
| 688a7630 | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/f16 | 93,184 | 23:43 | – | rx6900xt | 628/473 | 4128 | 182.78 / 28.17 | 83,865 | 162.10 / 28.55 |
| ae55c3a9 | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 98,304 | 20:46 | – | rtx4060 | 561/794 | 4423 | 244.51 / 28.17 | 90,439 | 222.22 / 23.62 |
| 152739be | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 115,456 | 23:43 | – | rx6900xt | 502/686 | 4180 | 169.50 / 23.55 | 106,219 | 145.64 / 21.99 |
| aec1e9d3 | HIP b13319 | selected | qualified ✓ | MTP+vision | q8_0/q8_0 | 135,680 | 23:43 | – | rx6900xt | 497/1028 | 4441 | 218.81 / 24.11 | 127,539 | 192.48 / 22.23 |
| 3796ef53 | HIP b13319 | selected | qualified ✓ | text | f16/f16 | 114,176 | 21:45 | – | – | 665/530 | 3870 | 246.30 / 15.48 | 105,041 | 219.69 / 14.67 |
| bb8d7c54 | Vulkan b13115 | selected | qualified ✓ | text | f16/f16 | 122,112 | 21:45 | – | – | 516/478 | 3714 | 166.96 / 15.10 | 112,343 | 141.12 / 14.38 |
| 540929fa | HIP b13319 | selected | qualified ✓ | text | f16/q8_0 | 141,568 | 21:45 | – | – | 503/510 | 3934 | 215.45 / 14.67 | 133,073 | 189.30 / 13.72 |
| 099ce6ec | Vulkan b13115 | selected | qualified ✓ | text | f16/q8_0 | 153,088 | 20:46 | – | – | 524/471 | 3747 | 148.90 / 13.97 | 143,902 | 126.18 / 12.74 |
| c36c7348 | HIP b13319 | selected | qualified ✓ | text | q8_0/q8_0 | 180,992 | 20:46 | – | – | 505/1072 | 3939 | 193.48 / 12.98 | 171,942 | 166.11 / 11.79 |
| fe1b1e5b | HIP b13319 | selected | qualified ✓ | vision | f16/f16 | 99,072 | 23:43 | – | rx6900xt | 505/722 | 4161 | 263.88 / 15.78 | 91,146 | 238.17 / 15.10 |
| 950cb410 | Vulkan b13115 | selected | qualified ✓ | vision | f16/f16 | 107,520 | 22:44 | – | rx6900xt | 596/467 | 3933 | 181.44 / 15.47 | 98,918 | 156.34 / 14.77 |
| 38a025a4 | HIP b13319 | selected | qualified ✓ | vision | f16/q8_0 | 122,368 | 22:44 | – | rx6900xt | 623/473 | 4183 | 233.69 / 15.15 | 112,578 | 204.14 / 14.36 |
| d61d570e | Vulkan b13115 | selected | qualified ✓ | vision | f16/q8_0 | 133,888 | 21:45 | – | rx6900xt | 644/466 | 3970 | 165.12 / 14.40 | 125,854 | 139.58 / 13.27 |
| 492ba87b | HIP b13319 | additional | qualified ✓ | vision | q8_0/q8_0 | 149,760 | 19:47 | – | rtx4060 | 607/1264 | 4245 | 209.27 / 14.15 | 140,774 | 184.96 / 13.10 |
| 5d901132 | HIP b13319 | selected | qualified ✓ | vision | q8_0/q8_0 | 158,464 | 19:47 | – | rtx4060 | 501/1044 | 4291 | 203.21 / 13.91 | 148,956 | 176.66 / 12.82 |

## qwen-rvn-iq4-xs · IQ4_XS

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 18068e8a | HIP b13319 | selected | qualified ✓ | MTP | f16/f16 | 121,600 | 23:43 | – | – | 589/472 | 4101 | 252.89 / 33.15 | 111,872 | 225.84 / 26.30 |
| 9f982a87 | Vulkan b13115 | selected | qualified ✓ | MTP | f16/f16 | 126,720 | 23:43 | – | – | 498/571 | 3879 | 150.85 / 29.21 | 116,582 | 127.07 / 23.85 |
| 97945525 | HIP b13319 | selected | qualified ✓ | MTP | f16/q8_0 | 137,984 | 23:43 | – | – | 639/686 | 4131 | 232.45 / 23.34 | 129,704 | 201.38 / 23.04 |
| 870eb0d2 | Vulkan b13115 | selected | qualified ✓ | MTP | f16/q8_0 | 151,552 | 21:45 | – | – | 830/650 | 3912 | 139.87 / 23.68 | 142,458 | 117.39 / 20.76 |
| d6908f45 | HIP b13319 | additional | qualified ✓ | MTP | q8_0/q8_0 | 178,176 | 22:44 | – | – | 619/1486 | 4188 | 201.25 / 23.18 | 169,267 | 173.19 / 21.45 |
| 557d7bd1 | HIP b13319 | selected | qualified ✓ | MTP | q8_0/q8_0 | 184,320 | 22:44 | – | – | 529/1328 | 4195 | 198.26 / 23.34 | 175,104 | 168.87 / 20.45 |
| 78a594fc | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/f16 | 105,984 | 20:46 | – | rtx4060 | 629/542 | 4365 | 268.38 / 30.24 | 97,505 | 241.67 / 30.25 |
| 548e794c | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/f16 | 107,264 | 23:43 | – | rx6900xt | 884/631 | 4110 | 169.21 / 31.84 | 98,682 | 144.87 / 28.67 |
| 1485e59b | HIP b13319 | additional | qualified ✓ | MTP+vision | f16/q8_0 | 112,640 | 20:46 | – | rtx4060 | 805/1084 | 4397 | 255.89 / 27.01 | 103,628 | 228.61 / 24.55 |
| 5d257dba | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 126,976 | 20:46 | – | rtx4060 | 559/506 | 4413 | 239.69 / 25.71 | 116,817 | 211.97 / 23.80 |
| fead07d0 | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 139,520 | 23:43 | – | rx6900xt | 622/635 | 4190 | 149.59 / 22.44 | 131,148 | 125.27 / 18.77 |
| 9cc68b39 | HIP b13319 | additional | qualified ✓ | MTP+vision | q8_0/q8_0 | 161,280 | 23:43 | – | rx6900xt | 659/1204 | 4420 | 214.72 / 23.30 | 151,603 | 188.19 / 21.53 |
| ab91f243 | HIP b13319 | selected | qualified ✓ | MTP+vision | q8_0/q8_0 | 170,240 | 23:43 | – | rx6900xt | 529/975 | 4496 | 210.08 / 24.35 | 161,728 | 180.18 / 20.08 |
| fe141fb7 | HIP b13319 | selected | qualified ✓ | text | f16/f16 | 131,840 | 21:45 | – | – | 807/612 | 3879 | 255.61 / 15.91 | 123,929 | 226.59 / 14.86 |
| 38c12fb6 | Vulkan b13115 | selected | qualified ✓ | text | f16/f16 | 138,240 | 21:45 | – | – | 690/648 | 3690 | 152.93 / 15.59 | 129,945 | 123.68 / 14.59 |
| 83b66b32 | HIP b13319 | additional | qualified ✓ | text | f16/q8_0 | 152,576 | 21:45 | – | – | 807/992 | 3900 | 229.71 / 15.32 | 143,421 | 199.45 / 14.20 |
| 4d96144f | HIP b13319 | selected | qualified ✓ | text | f16/q8_0 | 166,656 | 21:45 | – | – | 563/498 | 3910 | 219.43 / 14.84 | 158,323 | 189.41 / 13.64 |
| 95b0d0e0 | Vulkan b13115 | additional | research | text | f16/q8_0 | 174,080 | 20:46 | – | – | 654/646 | 3719 | 136.72 / 14.14 | 165,376 | 111.06 / 12.79 |
| 12c9dcad | Vulkan b13115 | selected | qualified ✓ | text | f16/q8_0 | 178,432 | 20:46 | – | – | 578/502 | 3726 | 134.94 / 14.06 | 169,510 | 111.54 / 12.56 |
| a402e99d | HIP b13319 | additional | qualified ✓ | text | q8_0/q8_0 | 199,936 | 20:46 | – | – | 719/1508 | 3945 | 197.84 / 13.15 | 189,939 | 167.01 / 11.83 |
| 74c58afc | HIP b13319 | selected | qualified ✓ | text | q8_0/q8_0 | 212,480 | 20:46 | – | – | 537/1216 | 3947 | 189.13 / 12.80 | 201,856 | 163.12 / 11.45 |
| 10ab460a | HIP b13319 | selected | qualified ✓ | vision | f16/f16 | 121,600 | 23:43 | – | rx6900xt | 593/574 | 4135 | 268.96 / 16.06 | 111,872 | 241.77 / 15.17 |
| becb3f12 | Vulkan b13115 | selected | qualified ✓ | vision | f16/f16 | 123,392 | 22:44 | – | rx6900xt | 778/645 | 3907 | 168.90 / 15.97 | 113,520 | 140.97 / 15.10 |
| 6056ce8d | HIP b13319 | additional | qualified ✓ | vision | f16/q8_0 | 134,912 | 22:44 | – | rx6900xt | 903/897 | 4136 | 247.37 / 15.72 | 126,817 | 217.61 / 14.68 |
| 4b8e87fd | HIP b13319 | selected | qualified ✓ | vision | f16/q8_0 | 147,456 | 22:44 | – | rx6900xt | 687/455 | 4156 | 235.78 / 15.39 | 138,608 | 203.43 / 14.30 |
| 69db0568 | Vulkan b13115 | additional | research | vision | f16/q8_0 | 154,624 | 21:45 | – | rx6900xt | 782/645 | 3994 | 150.24 / 14.61 | 145,346 | 125.40 / 13.43 |
| 4236141b | Vulkan b13115 | selected | qualified ✓ | vision | f16/q8_0 | 158,976 | 21:45 | – | rx6900xt | 708/501 | 3977 | 147.06 / 14.53 | 149,437 | 122.66 / 13.27 |
| 5153a7e8 | HIP b13319 | additional | qualified ✓ | vision | q8_0/q8_0 | 178,176 | 22:44 | – | rx6900xt | 625/1499 | 4166 | 214.17 / 13.64 | 169,267 | 180.74 / 12.35 |
| a3f7a0d3 | HIP b13319 | selected | qualified ✓ | vision | q8_0/q8_0 | 184,320 | 22:44 | – | rx6900xt | 535/1357 | 4208 | 211.41 / 13.46 | 175,104 | 181.10 / 12.17 |

## qwen-unsloth · UD-Q4_K_M

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 148c9710 | HIP b13319 | selected | qualified ✓ | MTP | f16/f16 | 102,400 | 23:43 | – | – | 889/511 | 4122 | 262.15 / 30.21 | 94,208 | 236.20 / 29.24 |
| ed58e40f | Vulkan b13115 | selected | qualified ✓ | MTP | f16/f16 | 110,336 | 23:43 | – | – | 742/479 | 3957 | 161.85 / 28.94 | 101,509 | 139.11 / 25.36 |
| fc8f413b | HIP b13319 | additional | qualified ✓ | MTP | f16/q8_0 | 114,432 | 23:43 | – | – | 963/762 | 4149 | 241.50 / 26.75 | 105,277 | 216.95 / 23.69 |
| 61a85ed4 | HIP b13319 | selected | qualified ✓ | MTP | f16/q8_0 | 121,088 | 23:43 | – | – | 847/496 | 4156 | 236.71 / 26.40 | 111,400 | 211.06 / 22.88 |
| 98641aeb | Vulkan b13115 | selected | qualified ✓ | MTP | f16/q8_0 | 142,336 | 23:43 | – | – | 494/526 | 4020 | 144.48 / 24.21 | 133,795 | 118.75 / 20.21 |
| b17302cd | HIP b13319 | selected | qualified ✓ | MTP | q8_0/q8_0 | 167,168 | 23:43 | – | – | 493/1107 | 4219 | 201.16 / 23.64 | 158,809 | 174.75 / 20.81 |
| 117524d9 | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/f16 | 87,040 | 20:46 | – | rtx4060 | 663/589 | 4561 | 276.09 / 32.78 | 78,336 | 254.19 / 31.32 |
| 7073f63e | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 92,416 | 25:41 | – | rx6900xt | 611/943 | 4499 | 274.39 / 28.90 | 83,174 | 252.81 / 23.39 |
| c113ca0e | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/f16 | 93,952 | 24:42 | – | rx6900xt | 494/668 | 4214 | 185.72 / 30.65 | 84,556 | 166.82 / 28.19 |
| 662b3bb1 | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 112,128 | 23:43 | – | rx6900xt | 1014/465 | 4229 | 169.61 / 25.40 | 103,157 | 147.39 / 23.01 |
| 0796c4c2 | HIP b13319 | selected | qualified ✓ | MTP+vision | q8_0/q8_0 | 133,888 | 24:42 | – | rx6900xt | 493/1003 | 4589 | 234.50 / 24.17 | 125,854 | 205.59 / 22.97 |
| c2a65e1b | HIP b13319 | selected | qualified ✓ | text | f16/f16 | 122,112 | 23:43 | – | – | 503/504 | 3930 | 254.09 / 15.35 | 112,343 | 227.88 / 14.55 |
| a28977a0 | Vulkan b13115 | selected | qualified ✓ | text | f16/f16 | 122,880 | 23:43 | – | – | 502/762 | 3762 | 163.10 / 15.29 | 113,049 | 138.88 / 14.47 |
| 76b9494d | HIP b13319 | selected | qualified ✓ | text | f16/q8_0 | 141,568 | 23:43 | – | – | 501/825 | 3962 | 232.41 / 14.78 | 133,073 | 200.89 / 13.80 |
| a0cc6a6b | Vulkan b13115 | selected | qualified ✓ | text | f16/q8_0 | 155,648 | 21:45 | – | – | 708/476 | 3795 | 146.02 / 14.10 | 146,309 | 122.52 / 12.95 |
| ead49f7c | HIP b13319 | selected | qualified ✓ | text | q8_0/q8_0 | 197,120 | 21:45 | – | – | 499/785 | 4008 | 191.59 / 12.70 | 187,264 | 164.66 / 11.46 |
| f675c000 | HIP b13319 | selected | qualified ✓ | vision | f16/f16 | 97,024 | 20:46 | – | rtx4060 | 471/914 | 4345 | 277.90 / 16.43 | 87,321 | 254.19 / 15.77 |
| 66532971 | Vulkan b13115 | selected | qualified ✓ | vision | f16/f16 | 99,072 | 23:43 | – | rx6900xt | 970/640 | 3966 | 189.06 / 15.97 | 91,146 | 164.49 / 15.35 |
| bb614af7 | HIP b13319 | selected | qualified ✓ | vision | f16/q8_0 | 110,336 | 24:42 | – | rx6900xt | 501/1032 | 4274 | 267.52 / 15.50 | 101,509 | 241.52 / 14.67 |
| 78b80f18 | Vulkan b13115 | selected | qualified ✓ | vision | f16/q8_0 | 134,400 | 23:43 | – | rx6900xt | 636/466 | 4011 | 163.72 / 14.55 | 126,336 | 139.15 / 13.40 |
| 8b1c4c57 | HIP b13319 | selected | qualified ✓ | vision | q8_0/q8_0 | 166,912 | 23:43 | – | rx6900xt | 503/500 | 4386 | 213.51 / 13.39 | 158,566 | 184.49 / 12.21 |

## qwen-unsloth-iq4-xs · UD-IQ4_XS

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1017d12d | HIP b13319 | additional | qualified ✓ | MTP | f16/f16 | 117,760 | 23:43 | – | – | 1349/967 | 4037 | 254.74 / 31.81 | 108,339 | 229.47 / 29.10 |
| 99a5e074 | HIP b13319 | selected | qualified ✓ | MTP | f16/f16 | 125,952 | 23:43 | – | – | 1187/579 | 4047 | 245.55 / 30.41 | 115,875 | 219.11 / 29.62 |
| 0018963b | HIP b13319 | additional | qualified ✓ | MTP | f16/q8_0 | 131,072 | 23:43 | – | – | 1443/1278 | 4065 | 233.45 / 25.47 | 123,207 | 205.12 / 24.41 |
| bea8439d | Vulkan b13115 | selected | qualified ✓ | MTP | f16/f16 | 131,584 | 23:43 | – | – | 1090/654 | 3836 | 145.28 / 26.98 | 123,688 | 117.66 / 24.57 |
| 1c6911fd | Vulkan b13115 | additional | research | MTP | f16/q8_0 | 139,008 | 24:42 | – | – | 706/2439 | 3880 | 154.28 / 23.38 | 130,667 | 130.63 / 20.01 |
| 09e6b8d5 | HIP b13319 | selected | qualified ✓ | MTP | f16/q8_0 | 148,480 | 23:43 | – | – | 1141/574 | 4087 | 218.71 / 24.24 | 139,571 | 192.17 / 23.42 |
| 2c947ca8 | Vulkan b13115 | selected | qualified ✓ | MTP | f16/q8_0 | 171,520 | 23:43 | – | – | 760/646 | 3881 | 127.58 / 23.42 | 162,944 | 104.60 / 17.69 |
| e19335f3 | HIP b13319 | additional | qualified ✓ | MTP | q8_0/q8_0 | 199,680 | 23:43 | – | – | 789/1461 | 4153 | 188.00 / 21.85 | 189,696 | 159.58 / 21.15 |
| 80786cf7 | HIP b13319 | selected | qualified ✓ | MTP | q8_0/q8_0 | 216,064 | 23:43 | – | – | 551/1045 | 4175 | 178.64 / 24.01 | 205,260 | 152.17 / 21.19 |
| 2217fac3 | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/f16 | 110,592 | 24:42 | – | rx6900xt | 865/497 | 4368 | 271.51 / 31.84 | 101,744 | 240.84 / 31.13 |
| ae48bc6f | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/f16 | 121,856 | 24:42 | – | rx6900xt | 612/625 | 4100 | 160.85 / 27.96 | 112,107 | 138.07 / 26.66 |
| b6bd0a6f | HIP b13319 | additional | qualified ✓ | MTP+vision | f16/q8_0 | 128,256 | 25:41 | – | rx6900xt | 705/741 | 4416 | 245.00 / 24.81 | 117,995 | 218.67 / 24.77 |
| 9686d097 | Vulkan b13115 | additional | research | MTP+vision | f16/q8_0 | 129,536 | 22:44 | – | rtx4060 | 494/1968 | 4318 | 155.47 / 24.85 | 119,173 | 133.87 / 22.91 |
| 5a1ed53f | HIP b13319 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 135,936 | 25:41 | – | rx6900xt | 551/455 | 4403 | 237.57 / 25.80 | 127,779 | 207.91 / 21.62 |
| a5e09818 | Vulkan b13115 | selected | qualified ✓ | MTP+vision | f16/q8_0 | 140,288 | 23:43 | – | rx6900xt | 1296/622 | 4188 | 148.92 / 23.14 | 131,870 | 124.17 / 20.61 |
| 0408f307 | HIP b13319 | additional | qualified ✓ | MTP+vision | q8_0/q8_0 | 173,312 | 24:42 | – | rx6900xt | 615/1255 | 4532 | 207.51 / 22.71 | 164,646 | 180.35 / 19.39 |
| 2cd295fd | HIP b13319 | selected | qualified ✓ | MTP+vision | q8_0/q8_0 | 178,688 | 24:42 | – | rx6900xt | 525/1127 | 4460 | 207.13 / 21.80 | 169,753 | 177.44 / 18.51 |
| 3325b4a0 | Vulkan b13319 | control | control | text | f16/f16 | 131,072 | 23:43 | – | – | 1093/1589 | 3639 | 158.24 / 16.46 | 123,207 | 131.38 / 15.28 |
| 0b7fb1fe | HIP b13319 | control | qualified | text | f16/f16 | 131,072 | 23:43 | – | – | 1093/1298 | 3819 | 254.04 / 16.39 | 123,207 | 221.50 / 15.29 |
| 95beed03 | HIP b13319 | control | control | text | f16/q8_0 | 131,072 | 23:43 | – | – | 1447/2375 | 3823 | 248.90 / 16.40 | 123,207 | 217.66 / 15.32 |
| 355383b3 | HIP b13319 | control | qualified | text | q8_0/q8_0 | 131,072 | 23:43 | – | – | 1789/3929 | 3823 | 251.78 / 15.65 | 123,207 | 226.17 / 14.43 |
| a1e850b5 | HIP b13319 | selected | qualified ✓ | text | f16/f16 | 148,480 | 23:43 | – | – | 747/546 | 3833 | 239.66 / 15.79 | 139,571 | 210.67 / 14.65 |
| e6430989 | Vulkan b13115 | additional | research | text | f16/f16 | 152,832 | 23:43 | – | – | 670/649 | 3681 | 139.74 / 15.51 | 143,662 | 113.04 / 14.47 |
| f229816d | Vulkan b13115 | selected | qualified ✓ | text | f16/f16 | 156,160 | 23:43 | – | – | 608/505 | 3668 | 139.51 / 15.49 | 146,790 | 110.93 / 14.31 |
| b7d4cf31 | Vulkan b13115 | additional | research | text | f16/q8_0 | 161,024 | 23:43 | – | – | 948/1916 | 3655 | 145.20 / 14.84 | 151,362 | 121.31 / 13.62 |
| 29961515 | HIP b13319 | selected | qualified ✓ | text | f16/q8_0 | 183,296 | 23:43 | – | – | 549/539 | 3879 | 206.16 / 14.78 | 174,131 | 174.80 / 13.48 |
| 58796cb6 | Vulkan b13115 | additional | research | text | f16/q8_0 | 185,088 | 23:43 | – | – | 532/1118 | 3688 | 130.24 / 14.00 | 175,833 | 107.74 / 12.65 |
| 678e5714 | Vulkan b13115 | additional | research | text | f16/q8_0 | 187,392 | 21:45 | – | – | 888/645 | 3672 | 129.22 / 14.22 | 178,022 | 104.07 / 12.82 |
| 3dc6d4fa | Vulkan b13115 | selected | qualified ✓ | text | f16/q8_0 | 191,744 | 21:45 | – | – | 814/501 | 3677 | 126.84 / 14.10 | 182,156 | 103.55 / 12.56 |
| c6cdc990 | HIP b13319 | additional | qualified ✓ | text | q8_0/q8_0 | 210,944 | 21:45 | – | – | 1023/1687 | 3898 | 186.88 / 13.18 | 200,396 | 160.90 / 11.74 |
| 733d8c8d | HIP b13319 | selected | qualified ✓ | text | q8_0/q8_0 | 242,688 | 21:45 | – | – | 561/955 | 3924 | 168.01 / 12.33 | 230,553 | 145.55 / 10.82 |
| c1cc8990 | HIP b13319 | selected | qualified ✓ | vision | f16/f16 | 131,840 | 20:46 | – | rtx4060 | 489/650 | 4261 | 253.34 / 16.60 | 123,929 | 222.34 / 15.48 |
| e18712f4 | Vulkan b13115 | selected | qualified ✓ | vision | f16/f16 | 131,840 | 20:46 | – | rtx4060 | 500/968 | 4099 | 156.03 / 16.54 | 123,929 | 130.00 / 15.45 |
| f073e658 | HIP b13319 | additional | qualified ✓ | vision | f16/q8_0 | 143,360 | 24:42 | – | rx6900xt | 611/1140 | 4174 | 243.85 / 15.63 | 134,758 | 212.70 / 14.52 |
| bb0425f4 | Vulkan b13115 | additional | research | vision | f16/q8_0 | 143,616 | 21:45 | – | rtx4060 | 466/2095 | 4112 | 157.03 / 15.55 | 134,999 | 133.42 / 14.40 |
| d879d55b | HIP b13319 | selected | qualified ✓ | vision | f16/q8_0 | 147,456 | 24:42 | – | rx6900xt | 529/1008 | 4154 | 239.85 / 15.51 | 138,608 | 211.01 / 14.37 |
| 7f64324b | Vulkan b13115 | additional | research | vision | f16/q8_0 | 165,120 | 23:43 | – | rx6900xt | 874/629 | 3922 | 144.31 / 14.70 | 156,864 | 119.73 / 13.31 |
| f96f81c9 | Vulkan b13115 | selected | qualified ✓ | vision | f16/q8_0 | 169,216 | 23:43 | – | rx6900xt | 802/493 | 3922 | 140.61 / 14.58 | 160,755 | 116.68 / 13.15 |
| e3e700da | HIP b13319 | additional | qualified ✓ | vision | q8_0/q8_0 | 188,928 | 23:43 | – | rx6900xt | 947/1172 | 4188 | 206.70 / 13.61 | 179,481 | 175.49 / 12.28 |
| 7983d2d9 | HIP b13319 | selected | qualified ✓ | vision | q8_0/q8_0 | 215,296 | 23:43 | – | rx6900xt | 563/564 | 4288 | 189.97 / 12.90 | 204,531 | 161.39 / 11.50 |
