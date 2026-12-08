# Cyber Tiel Coder 35B-A3B · UD-IQ4_XS

Target file `Cyber-Tiel-Coder-35B-A3B-MTP-UD-IQ4_XS.gguf` (18,119,934,272 bytes).

To find the effective arguments or replay a row, prepend `cyber-tiel-iq4-xs-` to its ID suffix.

[Configuration index](README.md) · [Runtime metadata](../metadata.json) · [Artifacts and replay instructions](../../../docs/reproduce.md)

Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.
GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.

| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| <a name="cyber-tiel-iq4-xs-cbaf2fe96779"></a>`cbaf2fe96779` | 32 | f16/f16 | mtp | — | 27:57 | — | 768.6 / 92.1 | 665.1 / 99.5 | 27,852 | 567.1 / 92.4 |
| <a name="cyber-tiel-iq4-xs-efb93163a3e1"></a>`efb93163a3e1` | 32 | f16/f16 | mtp | cuda | 25:59 | — | 750.1 / 89.0 | 648.7 / 92.2 | 27,852 | 560.8 / 86.2 |
| <a name="cyber-tiel-iq4-xs-8e5ff341d39f"></a>`8e5ff341d39f` | 32 | f16/f16 | off | amd | 25:59 | — | 807.3 / 77.5 | 706.4 / 73.1 | 27,852 | 630.3 / 69.6 |
| <a name="cyber-tiel-iq4-xs-bfab63eddd8b"></a>`bfab63eddd8b` | 32 | f16/f16 | off | — | 27:57 | — | 806.2 / 74.1 | 723.1 / 74.9 | 27,852 | 632.6 / 69.1 |
| <a name="cyber-tiel-iq4-xs-48627db9dea6"></a>`48627db9dea6` | 64 | f16/f16 | mtp | — | 27:57 | — | 761.8 / 92.2 | 545.4 / 88.6 | 58,982 | 438.1 / 83.7 |
| <a name="cyber-tiel-iq4-xs-d93c2c89f7dc"></a>`d93c2c89f7dc` | 64 | f16/f16 | mtp | amd | 25:59 | — | 748.9 / 95.1 | 545.7 / 85.1 | 58,982 | 434.2 / 78.4 |
| <a name="cyber-tiel-iq4-xs-7fb39e1c2533"></a>`7fb39e1c2533` | 64 | f16/f16 | off | amd | 25:59 | — | 804.1 / 77.3 | 590.2 / 67.4 | 58,982 | 490.1 / 63.4 |
| <a name="cyber-tiel-iq4-xs-aafcda569ffc"></a>`aafcda569ffc` | 64 | f16/f16 | off | — | 27:57 | — | 821.7 / 77.0 | 597.3 / 67.0 | 58,982 | 480.9 / 60.6 |
| <a name="cyber-tiel-iq4-xs-03e6da7951dd"></a>`03e6da7951dd` | 96 | q8_0/q8_0 | mtp | — | 27:57 | — | 757.1 / 88.4 | 429.5 / 68.5 | 90,439 | 297.3 / 58.6 |
| <a name="cyber-tiel-iq4-xs-3db316beaedc"></a>`3db316beaedc` | 96 | q8_0/q8_0 | mtp | amd | 27:57 | — | 738.8 / 89.3 | 427.6 / 67.1 | 90,439 | 295.3 / 53.1 |
| <a name="cyber-tiel-iq4-xs-54b28e0a49f2"></a>`54b28e0a49f2` | 96 | q8_0/q8_0 | off | amd | 25:59 | — | 794.3 / 76.5 | 473.5 / 64.3 | 90,439 | 338.2 / 56.0 |
| <a name="cyber-tiel-iq4-xs-a71667b69312"></a>`a71667b69312` | 96 | q8_0/q8_0 | off | — | 27:57 | — | 814.3 / 76.6 | 473.6 / 64.0 | 90,439 | 342.2 / 56.0 |
| <a name="cyber-tiel-iq4-xs-04d222ea9f13"></a>`04d222ea9f13` | 128 | q8_0/q8_0 | mtp | — | 27:57 | — | 755.3 / 88.2 | 373.6 / 59.3 | 123,207 | 246.3 / 48.8 |
| <a name="cyber-tiel-iq4-xs-a1b77306a807"></a>`a1b77306a807` | 128 | q8_0/q8_0 | mtp | amd | 27:57 | — | 750.8 / 90.4 | 371.1 / 65.3 | 123,207 | 246.2 / 50.3 |
| <a name="cyber-tiel-iq4-xs-ae3c961d0f8f"></a>`ae3c961d0f8f` | 128 | q8_0/q8_0 | off | amd | 25:59 | — | 791.1 / 76.6 | 423.6 / 60.6 | 123,207 | 279.2 / 50.3 |
| <a name="cyber-tiel-iq4-xs-d6ee2b382066"></a>`d6ee2b382066` | 128 | q8_0/q8_0 | off | — | 27:57 | — | 811.0 / 76.6 | 424.4 / 61.5 | 123,207 | 283.8 / 50.1 |
| <a name="cyber-tiel-iq4-xs-39920bab8310"></a>`39920bab8310` | 160 | q8_0/q8_0 | mtp | amd | 27:57 | — | 750.2 / 89.6 | 318.9 / 54.7 | 155,648 | 210.9 / 40.1 |
| <a name="cyber-tiel-iq4-xs-958d98a083f8"></a>`958d98a083f8` | 160 | q8_0/q8_0 | mtp | — | 27:57 | — | 757.7 / 88.1 | 319.8 / 59.6 | 155,648 | 211.7 / 40.2 |
| <a name="cyber-tiel-iq4-xs-3c955519dcb1"></a>`3c955519dcb1` | 160 | q8_0/q8_0 | off | — | 27:57 | — | 810.6 / 76.4 | 356.6 / 57.7 | 155,648 | 242.2 / 44.3 |
| <a name="cyber-tiel-iq4-xs-c3acc1f717f8"></a>`c3acc1f717f8` | 160 | q8_0/q8_0 | off | amd | 25:59 | — | 797.4 / 76.4 | 353.5 / 57.6 | 155,648 | 242.1 / 44.8 |
| <a name="cyber-tiel-iq4-xs-873ef8ee4465"></a>`873ef8ee4465` | 192 | q8_0/q8_0 | mtp | — | 27:57 | — | 755.9 / 87.4 | 283.5 / 54.8 | 186,777 | 188.0 / 36.5 |
| <a name="cyber-tiel-iq4-xs-e56d7882b67b"></a>`e56d7882b67b` | 192 | q8_0/q8_0 | mtp | amd | 27:57 | — | 747.6 / 90.7 | 283.4 / 51.0 | 186,777 | 186.1 / 36.7 |
| <a name="cyber-tiel-iq4-xs-13039553e91b"></a>`13039553e91b` | 192 | q8_0/q8_0 | off | amd | 25:59 | — | 795.6 / 76.8 | 322.4 / 54.4 | 186,777 | 215.1 / 40.3 |
| <a name="cyber-tiel-iq4-xs-c81629da927d"></a>`c81629da927d` | 192 | q8_0/q8_0 | off | — | 27:57 | — | 809.9 / 76.6 | 322.2 / 54.3 | 186,777 | 215.7 / 40.7 |
| <a name="cyber-tiel-iq4-xs-819220bd065f"></a>`819220bd065f` | 224 | q8_0/q8_0 | mtp | amd | 27:57 | — | 745.7 / 90.9 | 253.7 / 44.9 | 217,907 | 166.3 / 36.0 |
| <a name="cyber-tiel-iq4-xs-a86820e0f5a3"></a>`a86820e0f5a3` | 224 | q8_0/q8_0 | mtp | — | 27:57 | — | 754.8 / 88.3 | 257.4 / 52.5 | 217,907 | 164.3 / 33.0 |
| <a name="cyber-tiel-iq4-xs-5817dfb88acf"></a>`5817dfb88acf` | 224 | q8_0/q8_0 | off | amd | 25:59 | — | 787.9 / 74.8 | 290.2 / 51.6 | 217,907 | 193.9 / 37.9 |
| <a name="cyber-tiel-iq4-xs-906b48cd717c"></a>`906b48cd717c` | 224 | q8_0/q8_0 | off | — | 27:57 | — | 807.9 / 76.5 | 292.3 / 51.5 | 217,907 | 196.7 / 38.0 |
| <a name="cyber-tiel-iq4-xs-0c44b054fb1b"></a>`0c44b054fb1b` | 256 | q8_0/q8_0 | mtp | cuda | 23:61 | — | 726.3 / 89.0 | 235.7 / 47.1 | 249,036 | 150.5 / 31.6 |
| <a name="cyber-tiel-iq4-xs-b0d3c4d872a6"></a>`b0d3c4d872a6` | 256 | q8_0/q8_0 | mtp | — | 25:59 | — | 744.8 / 93.3 | 237.5 / 49.0 | 249,036 | 148.9 / 31.8 |
| <a name="cyber-tiel-iq4-xs-97281458bedb"></a>`97281458bedb` | 256 | q8_0/q8_0 | off | amd | 25:59 | — | 792.4 / 76.0 | 268.0 / 49.0 | 249,036 | 176.7 / 35.3 |
| <a name="cyber-tiel-iq4-xs-eaaa7fac82e6"></a>`eaaa7fac82e6` | 256 | q8_0/q8_0 | off | — | 25:59 | — | 791.6 / 74.6 | 271.6 / 48.8 | 249,036 | 176.0 / 35.2 |
