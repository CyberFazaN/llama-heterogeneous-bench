# Heterogeneous GPU inference with llama.cpp

Can a laptop GPU and a Thunderbolt eGPU serve models that exceed either card’s VRAM? This study measures how prompt processing, generation, and memory headroom change as a context fills on a mixed CUDA and RADV system.

**Unified Context Benchmark v1** covers **191 validated configurations**, **14 model artifacts**, and **907 measured checkpoint pairs**. Every selected configuration has a complete curve. The campaign spans 32K–256K allocated positions across Qwen3.8 27B, Inkling 2 Mini, and Cyber Tiel Coder 35B-A3B. It includes text, single-image vision, embedded MTP, DSpark, two Radeon-only controls, and a separately identified set of Cyber Tiel CPU expert-offload configurations.

The host uses an RTX 4060 Laptop GPU (8 GB, CUDA), an RX 6900 XT (16 GB, RADV/Vulkan) over Thunderbolt 4, and a Core i9-13900H with 46.67 GiB OS-visible RAM. The campaign ran on Arch Linux with upstream llama.cpp **b12933**, commit `51b2562cd`. [Environment and placement](docs/hardware.md)

![Local PP and generation rates for three configurations, plotted against actual occupied context](figures/example-curves.svg)

Markers show measured checkpoints. Lines connect observations as a reading aid. The configurations use different models and workloads.

## What the measurements show

| Comparison | Result |
| --- | --- |
| Initial to Near across all 191 curves | Median local prompt processing (PP) fell **51.5%**, generation (TG) **20.2%**, and cumulative incremental PP **37.5%**. |
| Larger allocations at the same 8,192 occupied positions, 80 compatible comparisons | Median change was **−0.15% PP** and **−0.06% TG**. Full-run free VRAM minima fell by a median **348 MiB CUDA / 979 MiB Radeon**. |
| Embedded MTP against speculation off | Dense Qwen gained **76.8% median Near TG** in 17 matched pairs. Cyber Tiel IQ4_XS moved from **+15.4% Initial** to **−5.9% Near** across eight matched pairs. |
| Inkling DSpark against speculation off | Seven matched pairs gained **39.6% median Near TG**. Two started slower and crossed above their controls by the next measured depth. |
| Long context without CPU expert offload | Cyber Tiel IQ4_XS, 256K allocation, speculation off reached **249,036 occupied positions** in both text and vision at about **176 local PP / 35 TG**. Both GPUs retained over 1 GiB of sampled free VRAM in those runs. |

Initial is exactly 8,192 occupied positions in every slot. Near depends on the allocated capacity and leaves room for the probe and continuation. Each checkpoint pairs a 512-position text prefill probe with a 256-token continuation. The rates describe one workload per configuration and depth on this host. Local PP, bulk ingestion, cold prefill, and end-to-end response latency describe different operations. [Benchmark methodology](docs/methodology.md) · [Analysis and limitations](docs/analysis.md)

## Explore and reproduce

- Browse the [configuration index](data/v1/results/README.md) for all 14 artifacts and 191 configurations. Model tables show Initial, Mid, and Near rates with the exact Near occupancy.
- Download [all checkpoints](data/v1/checkpoints.csv), [effective server arguments and metadata](data/v1/metadata.json), or [raw telemetry](data/v1/telemetry.tar.gz). The [data dictionary](data/v1/README.md) explains joins, fields, phase summaries, and missing values.
- Rebuild tables and figures from public data or reconstruct a benchmark workload using the [reproduction instructions](docs/reproduce.md).
- Read the [placement remediation](legacy/remediation/README.md) for the seven resolved Radeon headroom cases. Earlier cold-prefill, backend, and fork experiments are in the [historical archive](legacy/README.md).

The selected inventory covers one hardware stack and one pinned engine build. The curves describe sampled operating points with reserve and guard checks. Capacity-end stability, portability to other systems, and model quality fall outside the measurement scope.
