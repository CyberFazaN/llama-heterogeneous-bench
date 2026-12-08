# Radeon headroom remediation

The initial v1 campaign completed 184 curves and 872 checkpoint pairs. Seven configurations crossed their Radeon headroom floors during Near buildup. Two passed unchanged retests and five passed with revised placement. The final dataset carries the original successful curves and decoded telemetry forward. Each of the seven replacement curves uses one complete run at its final settings.

All seven retained the same model artifact, allocation, Q8_0 K/V, and feature mode. PP and TG differences below are medians over four shared occupied depths from the original partial run and the completed trial. No original Near pair was available.

| Configuration | Change | Near occupied | Near PP / TG | Final free CUDA / Radeon MiB | Shared-depth PP / TG |
| --- | --- | ---: | ---: | ---: | ---: |
| Cyber Tiel Q4_K_XL 96K MTP text | Add routed expert block 13 to CPU alongside block 12 | 90,439 | 249.7 / 52.6 | 995 / 761 | −8.1% / −2.3% |
| Cyber Tiel Q4_K_XL 128K MTP vision | 25:59 → 27:57; add CPU expert block 16 | 123,207 | 173.4 / 38.8 | 1,085 / 849 | −8.3% / −4.9% |
| Cyber Tiel Q4_K_XL 128K MTP text | 25:59 → 27:57; add CPU expert block 14 | 123,207 | 189.3 / 40.4 | 1,089 / 817 | −5.8% / −1.6% |
| Cyber Tiel Q4_K_XL 128K vision | 27:57 → 29:55; projector and CPU expert list fixed | 123,207 | 235.6 / 44.9 | 621 / 777 | −0.5% / +0.1% |
| Cyber Tiel Q4_K_XL 224K text | Unchanged | 217,907 | 142.4 / 33.7 | 1,531 / 565 | −0.7% / +0.8% |
| AtomicChat AD-Q4_K 128K DSpark vision | Drafter Radeon → CUDA; 6:43 target and CUDA projector fixed | 123,207 | 183.8 / 45.3 | 796 / 1,140 | −3.1% / −16.7% |
| AtomicChat IQ4_XS 160K DSpark vision | Unchanged | 155,648 | 162.6 / 42.7 | 2,186 / 409 | −1.4% / −0.4% |

The split-only Cyber Tiel change shifted the tightest margin to CUDA. Moving the AtomicChat drafter recovered about 791 MiB of minimum Radeon headroom and cost 15.5–18.2% TG across four shared points. The 160K unchanged retest passed with just 9.05 MiB above its Radeon floor. These cases show why the smaller per-device reserve can bind even when aggregate free VRAM looks sufficient. The two unchanged retests also show trial-to-trial variation under identical settings.

Time-bracketed Radeon measurements showed board VRAM excursions of hundreds of MiB with only small changes in the server’s sampled DRM counts. Some persisted across the bracketed reads. The available measurements cannot attribute them to individual buffers or a specific allocator mechanism. Earlier guard stops did not establish hard context limits, and the final runs passed with the same floors.

[Original partial curve evidence](original-partial.json) · [Final configuration IDs](mapping.json) · [Common-depth differences](shared-depth-deltas.csv) · [Full and reduced-scope trials](trials.json) · [Final configurations](../../data/v1/results/README.md)
