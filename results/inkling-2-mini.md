# Inkling 2 Mini

Completed full measurements. Rates are local PP / TG in tokens/s at 75% and near capacity. Depth precedes the final 512 + 256 pair. A star marks a separately measured alternative.

Cuts and minimum free MiB use RTX / Radeon order. CPU lists routed block IDs. Host is peak mandatory MiB. KV is key/value. Selected denotes the Qwen comparison sample. Additional includes independent alternatives. Control marks focused tests. Only rows marked ✓ enter the [capacity selection](../METHOD.md#evidence-classes). [Method and file keys](../METHOD.md) · [Findings](../FINDINGS.md)

## inkling-atomicchat · AD-Q4_K

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3b9dfd7e | Vulkan b13115 | additional | qualified ✓ | DSpark | f16/f16 | 99,328 | 6:43 | – | – | 3478/512 | 4103 | 258.34 / 48.09 | 91,381 | 244.31 / 49.76 |
| b16d9792 | Vulkan b13115 | additional | qualified ✓ | DSpark | f16/q8_0 | 131,072 | 6:43 | – | – | 3202/502 | 3778 | 228.15 / 46.28 | 123,207 | 203.59 / 42.90 |
| 4f701e5a | Vulkan b13115 | additional | qualified ✓ | DSpark+vision | f16/f16 | 93,440 | 6:43 | – | rtx4060 | 2540/472 | 4646 | 256.86 / 52.61 | 84,096 | 236.61 / 39.39 |
| db6daabf | Vulkan b13115 | additional | qualified ✓ | DSpark+vision | f16/q8_0 | 120,832 | 6:43 | – | rtx4060 | 2236/465 | 4387 | 230.72 / 46.21 | 111,165 | 212.59 / 43.88 |
| b69c6f24 | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 131,328 | 6:43 | – | – | 3046/502 | 4215 | 236.68 / 32.22 | 123,448 | 196.09 / 29.96 |
| bbbf0935 | Vulkan b13115 | additional | qualified ✓ | text | f16/q8_0 | 169,728 | 6:43 | – | – | 2614/464 | 3977 | 206.82 / 32.30 | 161,241 | 176.61 / 29.52 |
| cd5024be | Vulkan b13115 | additional | qualified ✓ | vision | f16/f16 | 132,352 | 6:43 | – | rtx4060 | 2276/471 | 4598 | 225.63 / 32.09 | 124,410 | 202.67 / 30.33 |
| 0f80f127 | Vulkan b13115 | additional | qualified ✓ | vision | f16/q8_0 | 169,728 | 6:43 | – | rtx4060 | 1850/464 | 4368 | 201.41 / 31.99 | 161,241 | 175.97 / 29.31 |

## inkling-atomicchat-iq4-xs · AD-IQ4_XS

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4a0cf3e2 | Vulkan b13115 | additional | qualified ✓ | DSpark | f16/f16 | 131,072 | 6:43 | – | – | 3694/421 | 4152 | 237.51 / 48.48 | 123,207 | 203.19 / 45.63 |
| 171d33f2 | Vulkan b13115 | additional | qualified ✓ | DSpark | f16/q8_0 | 168,960 | 6:43 | – | – | 3350/582 | 3818 | 205.97 / 37.84 | 160,512 | 179.18 / 40.60 |
| 7b9e5659 | Vulkan b13115 | additional | qualified ✓ | DSpark+vision | f16/f16 | 131,072 | 6:43 | – | rtx4060 | 2930/421 | 4603 | 238.82 / 48.29 | 123,207 | 205.03 / 46.00 |
| 79e25027 | Vulkan b13115 | additional | qualified ✓ | DSpark+vision | f16/q8_0 | 168,960 | 6:43 | – | rtx4060 | 2586/582 | 4265 | 206.28 / 36.74 | 160,512 | 180.44 / 41.42 |
| c362c4b3 | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 164,864 | 6:43 | – | – | 3180/501 | 4328 | 209.41 / 32.02 | 156,620 | 176.62 / 28.62 |
| cebf1d68 | Vulkan b13115 | additional | qualified ✓ | text | f16/q8_0 | 210,688 | 6:43 | – | – | 2654/503 | 4141 | 180.88 / 30.44 | 200,153 | 157.53 / 28.10 |
| a5be124b | Vulkan b13115 | additional | qualified ✓ | vision | f16/f16 | 165,888 | 6:43 | – | rtx4060 | 2410/470 | 4703 | 208.68 / 30.77 | 157,593 | 180.39 / 28.86 |
| 25a21d2c | Vulkan b13115 | additional | qualified ✓ | vision | f16/q8_0 | 210,688 | 6:43 | – | rtx4060 | 1890/503 | 4520 | 177.58 / 30.40 | 200,153 | 158.82 / 28.13 |

## inkling-orcarouter · Mix-16G

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3275d378 | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 145,408 | 6:43 | – | – | 3222/465 | 4190 | 216.31 / 31.50 | 136,683 | 195.92 / 29.32 |
| 348c43a8 | Vulkan b13115 | additional | qualified ✓ | text | f16/q8_0 | 186,112 | 6:43 | – | – | 2754/464 | 3963 | 193.90 / 31.50 | 176,806 | 164.09 / 28.74 |

## inkling-unbound · Q4_K_M

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 646ddf45 | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 109,568 | 6:43 | – | – | 2470/467 | 3917 | 255.04 / 32.63 | 100,802 | 227.53 / 31.05 |
| 94fb4776 | Vulkan b13115 | additional | qualified ✓ | text | f16/q8_0 | 140,544 | 6:43 | – | – | 2118/469 | 3651 | 222.15 / 32.78 | 132,111 | 197.07 / 30.42 |

## inkling-unbound-q8-projector · Q4_K_M

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2bfe064b | Vulkan b13115 | additional | qualified ✓ | vision | f16/f16 | 109,568 | 6:43 | – | rtx4060 | 1996/467 | 4145 | 251.44 / 32.64 | 100,802 | 225.50 / 31.28 |
| 985b526e | Vulkan b13115 | additional | qualified ✓ | vision | f16/q8_0 | 139,008 | 6:43 | – | rtx4060 | 1658/506 | 3925 | 218.81 / 32.48 | 130,667 | 197.01 / 30.44 |

## inkling-unsloth · UD-Q4_K_M

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 288edc68 | Vulkan b13115 | additional | qualified ✓ | DSpark | f16/f16 | 89,088 | 6:43 | – | – | 3766/515 | 4212 | 260.25 / 48.21 | 80,179 | 235.93 / 43.38 |
| 007b6209 | Vulkan b13115 | additional | qualified ✓ | DSpark+vision | f16/f16 | 84,480 | 6:43 | – | rtx4060 | 2844/454 | 4648 | 253.05 / 49.65 | 76,032 | 241.88 / 38.17 |
| ff4d8b20 | Vulkan b13115 | additional | qualified ✓ | DSpark+vision | f16/q8_0 | 107,520 | 6:43 | – | rtx4060 | 2582/498 | 4345 | 233.47 / 38.37 | 98,918 | 220.51 / 44.87 |
| 3a044d23 | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 121,856 | 6:43 | – | – | 3352/465 | 4307 | 239.45 / 31.85 | 112,107 | 212.78 / 30.27 |
| 3d4e6707 | Vulkan b13115 | additional | qualified ✓ | text | f16/q8_0 | 156,160 | 6:43 | – | – | 2960/466 | 4051 | 203.24 / 32.17 | 146,790 | 183.17 / 29.94 |
| 2e9c49a5 | Vulkan b13115 | additional | qualified ✓ | vision | f16/f16 | 121,856 | 6:43 | – | rtx4060 | 2590/465 | 4556 | 236.98 / 32.15 | 112,107 | 211.13 / 30.90 |
| 14f7931a | Vulkan b13115 | additional | qualified ✓ | vision | f16/q8_0 | 156,160 | 6:43 | – | rtx4060 | 2198/466 | 4337 | 204.52 / 31.58 | 146,790 | 180.19 / 30.01 |

## inkling-unsloth-iq4-xs · UD-IQ4_XS

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4cf8b639 | Vulkan b13115 | additional | qualified ✓ | DSpark | f16/q8_0 | 151,552 | 6:43 | – | – | 3326/507 | 3934 | 210.10 / 37.56 | 142,458 | 184.81 / 40.78 |
| c3633585 | Vulkan b13115 | additional | qualified ✓ | DSpark+vision | f16/f16 | 114,688 | 6:43 | – | rtx4060 | 2886/530 | 4563 | 238.41 / 45.86 | 105,512 | 208.25 / 38.72 |
| 07a3eef8 | Vulkan b13115 | additional | qualified ✓ | DSpark+vision | f16/q8_0 | 148,480 | 6:43 | – | rtx4060 | 2580/583 | 4240 | 207.75 / 36.92 | 139,571 | 187.35 / 38.63 |
| c8792672 | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 149,248 | 6:43 | – | – | 3164/469 | 4420 | 208.49 / 30.51 | 140,293 | 179.95 / 28.72 |
| 66dda487 | Vulkan b13115 | additional | qualified ✓ | text | f16/q8_0 | 190,976 | 6:43 | – | – | 2688/468 | 4191 | 187.17 / 30.10 | 181,427 | 162.45 / 27.90 |
| da9f4c7c | Vulkan b13115 | additional | qualified ✓ | vision | f16/f16 | 149,248 | 6:43 | – | rtx4060 | 2402/469 | 4677 | 204.20 / 30.43 | 140,293 | 177.81 / 28.82 |
| 5b9b6b2e | Vulkan b13115 | additional | qualified ✓ | vision | f16/q8_0 | 189,440 | 6:43 | – | rtx4060 | 1936/505 | 4448 | 185.59 / 30.56 | 179,968 | 163.13 / 28.09 |

## inkling-unsloth-iq4-xs-serial-dspark · UD-IQ4_XS

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6d9585ff | Vulkan b13115 | additional | qualified ✓ | DSpark | f16/f16 | 114,944 | 6:43 | – | – | 3646/522 | 4267 | 239.51 / 43.68 | 105,748 | 212.15 / 42.41 |

## inkling-unsloth-q4-k-m-serial-dspark · UD-Q4_K_M

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 409f6453 | Vulkan b13115 | additional | qualified ✓ | DSpark | f16/q8_0 | 117,760 | 6:43 | – | – | 3516/506 | 3872 | 230.96 / 46.76 | 108,339 | 207.77 / 44.20 |
