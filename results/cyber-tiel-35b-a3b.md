# Cyber Tiel Coder 35B-A3B

Completed full measurements. Rates are local PP / TG in tokens/s at 75% and near capacity. Depth precedes the final 512 + 256 pair. A star marks a separately measured alternative.

Cuts and minimum free MiB use RTX / Radeon order. CPU lists routed block IDs. Host is peak mandatory MiB. KV is key/value. Selected denotes the Qwen comparison sample. Additional includes independent alternatives. Control marks focused tests. Only rows marked ✓ enter the [capacity selection](../METHOD.md#evidence-classes). [Method and file keys](../METHOD.md) · [Findings](../FINDINGS.md)

## cyber-tiel-iq4-xs · UD-IQ4_XS

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 60901cbc | HIP b13319 | control | control | MTP | f16/f16 | 32,768 | 14:28 | – | – | 1891/4048 | 3252 | 895.08 / 94.17 | 27,852 | 899.30 / 96.71 |
| 93462aa2 | Vulkan b13115 | additional | qualified ✓ | MTP | f16/f16 | 262,144 | 14:28 | – | – | 502/784 | 3166 | 209.14 / 50.15 | 249,036 | 169.51 / 51.38 |
| 24f5f119 | HIP b13319 | additional | research | MTP | f16/q8_0 | 262,144 | 13:29 | – | – | 1009/421 | 3542 | 349.81 / 37.69 | 249,036 | 292.37 / 36.61 |
| bdbd4502 | Vulkan b13115 | additional | research | MTP | f16/q8_0 | 262,144 | 13:29 | – | – | 1020/1345 | 3206 | 202.74 / 45.64 | 249,036 | 165.37 / 46.10 |
| 10c65ffe | Vulkan b13115 | additional | qualified ✓ | MTP+vision | f16/f16 | 213,248 | 12:30 | – | rtx4060 | 452/773 | 3596 | 240.27 / 59.57 | 202,585 | 202.53 / 50.84 |
| 23e32438 | Vulkan b13115 | additional | qualified ✓ | MTP+vision | f16/q8_0 | 259,840 | 14:28 | – | rx6900xt | 634/649 | 3551 | 203.40 / 48.80 | 246,848 | 166.99 / 43.67 |
| 3ce446f4 | Vulkan b13115 | additional | qualified ✓ | MTP+vision | f16/f16 | 262,144 | 13:29 | 0, 1, 2, 13 | rtx4060 | 692/740 | 5094 | 175.79 / 47.94 | 249,036 | 150.80 / 45.12 |
| c4dfa074 | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 262,144 | 13:29 | – | – | 904/1354 | 2971 | 240.83 / 43.56 | 249,036 | 197.99 / 37.12 |
| 8618c700 | HIP b13319 | additional | research | text | f16/f16 | 262,144 | 13:29 | – | – | 891/995 | 3362 | 402.90 / 40.53 | 249,036 | 338.84 / 36.19 |
| 53ee4afb | HIP b13319 | additional | research | text | f16/q8_0 | 262,144 | 13:29 | – | – | 1011/1592 | 3348 | 394.03 / 37.12 | 249,036 | 330.86 / 32.57 |
| c95343ca | Vulkan b13115 | additional | research | text | f16/q8_0 | 262,144 | 13:29 | – | – | 1022/2194 | 2969 | 233.31 / 37.83 | 249,036 | 190.44 / 33.69 |
| 8b58884a | HIP b13319 | control | control | vision | f16/f16 | 32,768 | 14:28 | – | rx6900xt | 1891/3302 | 3343 | 948.49 / 67.84 | 27,852 | 962.50 / 65.09 |
| 6641635a | Vulkan b13115 | additional | qualified ✓ | vision | f16/f16 | 262,144 | 14:28 | – | rx6900xt | 504/630 | 3245 | 240.92 / 43.61 | 249,036 | 199.57 / 37.59 |
| 4a992267 | Vulkan b13115 | additional | research | vision | f16/q8_0 | 262,144 | 11:31 | – | rtx4060 | 1056/1011 | 3449 | 214.91 / 36.38 | 249,036 | 175.88 / 32.17 |

## cyber-tiel-q4-k-xl · UD-Q4_K_XL

| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host | 75% | Near depth | Near PP / TG |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 23eea81d | Vulkan b13115 | additional | qualified ✓ | MTP | f16/f16 | 74,240 | 13:29 | – | – | 546/499 | 2925 | 448.00 / 83.71 | 66,816 | 430.06 / 82.90 |
| 915a1979 | Vulkan b13115 | additional | qualified ✓ | MTP | f16/q8_0 | 92,160 | 13:29 | – | – | 488/548 | 2956 | 425.03 / 77.66 | 82,944 | 383.23 / 71.68 |
| acd442d2 | Vulkan b13115 | additional | qualified ✓ | MTP | f16/f16 | 131,072 | 15:27 | 11, 12, 13, 14 | – | 882/597 | 4855 | 290.65 / 64.86 | 123,207 | 235.19 / 57.99 |
| 4b7f4a5b | Vulkan b13115 | additional | qualified ✓ | MTP | f16/q8_0 | 131,072 | 12:30 | 12, 13, 14 | – | 728/949 | 4356 | 261.23 / 59.95 | 123,207 | 229.30 / 52.90 |
| b026b26c | Vulkan b13115 | additional | qualified ✓ | MTP | f16/f16 | 196,608 | 12:30 | 0, 12, 13, 14, 15, 16, 17 | – | 600/809 | 6354 | 177.55 / 51.65 | 186,777 | 158.80 / 45.47 |
| 56c65ee0 | Vulkan b13115 | additional | qualified ✓ | MTP | f16/q8_0 | 196,608 | 14:28 | 0, 1, 2, 14, 34 | – | 694/721 | 5522 | 190.45 / 51.79 | 186,777 | 162.56 / 42.03 |
| 14561240 | Vulkan b13115 | additional | qualified ✓ | MTP | f16/f16 | 262,144 | 13:29 | 0, 1, 2, 13, 14, 15, 16, 17, 18, 19 | – | 714/725 | 7956 | 146.35 / 39.99 | 249,036 | 125.44 / 39.52 |
| 0e8c00a9 | Vulkan b13115 | additional | qualified ✓ | MTP | f16/q8_0 | 262,144 | 11:31 | 11, 12, 13, 14, 15, 16, 17, 18 | – | 906/753 | 6922 | 136.60 / 38.45 | 249,036 | 116.12 / 36.95 |
| 256bfd8c | Vulkan b13115 | additional | qualified ✓ | MTP+vision | f16/f16 | 131,072 | 11:31 | 0, 11, 12, 13, 14, 15 | rtx4060 | 606/646 | 6235 | 216.45 / 60.35 | 123,207 | 187.32 / 52.04 |
| 738b80e2 | Vulkan b13115 | additional | qualified ✓ | MTP+vision | f16/q8_0 | 131,072 | 12:30 | 12, 13, 14, 15, 16 | rx6900xt | 728/757 | 5555 | 232.39 / 49.00 | 123,207 | 208.31 / 49.95 |
| 1932c057 | Vulkan b13115 | additional | qualified ✓ | MTP+vision | f16/f16 | 196,608 | 10:32 | 0, 10, 11, 12, 13, 14, 15, 16, 17, 18 | rtx4060 | 836/814 | 8217 | 148.06 / 43.38 | 186,777 | 131.29 / 42.80 |
| f4084ad5 | Vulkan b13115 | additional | qualified ✓ | MTP+vision | f16/q8_0 | 196,608 | 16:26 | 10, 11, 12, 13, 14, 15, 36, 37 | rx6900xt | 860/861 | 7076 | 178.99 / 43.70 | 186,777 | 154.51 / 41.79 |
| 2bf58968 | Vulkan b13115 | additional | qualified ✓ | MTP+vision | f16/f16 | 262,144 | 11:31 | 0, 1, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20 | rtx4060 | 582/603 | 9324 | 123.41 / 42.25 | 249,036 | 108.66 / 36.11 |
| db6514cf | Vulkan b13115 | additional | qualified ✓ | MTP+vision | f16/q8_0 | 262,144 | 17:25 | 9, 10, 11, 12, 13, 14, 15, 16, 35, 36 | rx6900xt | 808/651 | 8083 | 145.70 / 39.12 | 249,036 | 127.68 / 32.75 |
| 9eef9ec8 | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 83,456 | 13:29 | – | – | 492/927 | 2838 | 485.63 / 63.27 | 75,110 | 440.86 / 60.31 |
| de7fba63 | Vulkan b13115 | additional | qualified ✓ | text | f16/q8_0 | 99,584 | 12:30 | – | – | 954/515 | 2847 | 450.13 / 54.84 | 91,617 | 406.71 / 53.12 |
| 6085441b | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 131,072 | 14:28 | 0, 1 | – | 522/772 | 3912 | 344.83 / 53.74 | 123,207 | 277.11 / 49.72 |
| 42f4f786 | Vulkan b13115 | additional | qualified ✓ | text | f16/q8_0 | 131,072 | 13:29 | 1 | – | 744/684 | 3420 | 348.01 / 50.74 | 123,207 | 297.86 / 46.45 |
| 5554df40 | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 196,608 | 14:28 | 0, 1, 2, 14, 15 | – | 614/786 | 5384 | 235.55 / 42.32 | 186,777 | 204.73 / 38.35 |
| 88e839d1 | Vulkan b13115 | additional | qualified ✓ | text | f16/q8_0 | 196,608 | 13:29 | 11, 12, 36, 38 | – | 806/944 | 4851 | 220.96 / 37.10 | 186,777 | 190.46 / 33.50 |
| feeeb2a4 | Vulkan b13115 | additional | qualified ✓ | text | f16/f16 | 262,144 | 13:29 | 0, 1, 2, 13, 14, 15, 16, 17 | – | 718/762 | 6842 | 160.42 / 34.86 | 249,036 | 140.16 / 31.13 |
| 00ef9b61 | Vulkan b13115 | additional | qualified ✓ | text | f16/q8_0 | 262,144 | 17:25 | 9, 10, 11, 12, 13, 14, 15, 16 | – | 812/1691 | 6754 | 192.48 / 31.72 | 249,036 | 162.07 / 27.39 |
| 39bc21dd | Vulkan b13115 | additional | qualified ✓ | vision | f16/f16 | 34,560 | 13:29 | – | rx6900xt | 790/484 | 2993 | 676.79 / 72.88 | 29,376 | 612.20 / 71.48 |
| 47d5b848 | Vulkan b13115 | additional | qualified ✓ | vision | f16/q8_0 | 48,896 | 11:31 | – | rtx4060 | 668/484 | 3310 | 624.70 / 67.42 | 41,561 | 568.92 / 66.03 |
| 42668265 | Vulkan b13115 | additional | qualified ✓ | vision | f16/f16 | 131,072 | 13:29 | 1, 34, 38, 39 | rx6900xt | 560/640 | 5142 | 263.23 / 49.10 | 123,207 | 235.62 / 45.89 |
| 5c360aed | Vulkan b13115 | additional | qualified ✓ | vision | f16/q8_0 | 131,072 | 10:32 | 10, 11, 34, 38 | rtx4060 | 748/904 | 5205 | 253.25 / 44.69 | 123,207 | 224.46 / 41.39 |
| 97b0b489 | Vulkan b13115 | additional | qualified ✓ | vision | f16/f16 | 196,608 | 14:28 | 0, 1, 2, 14, 15, 16, 17 | rx6900xt | 614/593 | 6551 | 191.32 / 39.98 | 186,777 | 168.02 / 36.49 |
| a1cd6eb6 | Vulkan b13115 | additional | qualified ✓ | vision | f16/q8_0 | 196,608 | 10:32 | 0, 10, 11, 12, 13, 14, 15 | rtx4060 | 836/963 | 6631 | 182.83 / 35.66 | 186,777 | 157.88 / 32.15 |
| 70a9dffc | Vulkan b13115 | additional | qualified ✓ | vision | f16/f16 | 262,144 | 11:31 | 11, 12, 13, 14, 15, 16, 17, 34, 38, 39 | rx6900xt | 718/552 | 8014 | 141.09 / 33.60 | 249,036 | 124.77 / 30.54 |
| 03ba7b79 | Vulkan b13115 | additional | qualified ✓ | vision | f16/q8_0 | 262,144 | 10:32 | 0, 10, 11, 12, 13, 14, 15, 17 | rtx4060 | 558/643 | 7141 | 150.61 / 30.72 | 249,036 | 130.08 / 27.35 |
