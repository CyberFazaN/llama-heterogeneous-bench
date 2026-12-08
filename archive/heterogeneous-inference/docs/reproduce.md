# Reproduce the analysis and workload

## Rebuild tables and figures

Run from the archive directory with Python 3.10 or later. Verification uses the standard library. Figure generation was tested with Matplotlib 3.11.2. Use an existing environment or a project-local virtual environment for plotting.

```sh
cd archive/heterogeneous-inference
python3 -B tools/report.py --check-only
python3 -B tools/report.py
python3 -B tools/follow_up.py --check-only
python3 -B tools/follow_up.py
```

The report tool verifies exact checkpoint policy, rate arithmetic, contiguous committed build spans, native TG convention, resource floors, and the seven remediation mappings. It regenerates model tables, compatible comparisons, summary statistics, and SVGs. A campaign directory can be selected with `--campaign`. The baseline tool targets the finalized b12933 inventory. The follow-up tool verifies the published cohorts and regenerates their configuration pages, cohort summary and SVG. The release importer, `tools/import_v1.py`, accepts the authorized source export and audit directories. Public regeneration uses only published inputs.

## Reconstruct a benchmark request sequence

Use the configuration’s recorded upstream llama.cpp build with CUDA and Vulkan backends and the correct model assets. Check out the full commit recorded in the [engine provenance](hardware.md). Use `llama-server --list-devices` to resolve local backend ordinals first. Start with a clean llama.cpp/backend environment and keep the printed overrides. The command below selects a b12933 256K Q8_0 non-speculative text example.

```sh
python3 -B tools/replay.py cyber-tiel-iq4-xs-eaaa7fac82e6 command \
  --target /models/Cyber-Tiel-Coder-35B-A3B-MTP-UD-IQ4_XS.gguf \
  --cuda CUDA0 --radeon Vulkan2
```

Copy the printed command into a shell, redirect its output and errors to a fresh `server.log`, and wait for server readiness. For vision or DSpark use the same command generator with `--projector` or `--draft` pointing to the matching file. Run the measurement client against the fresh slot with a clone of the upstream repository that contains the pinned workload corpus revision (b12933), including for later-engine runs.

```sh
python3 -B tools/replay.py cyber-tiel-iq4-xs-eaaa7fac82e6 measure \
  --upstream /src/llama.cpp --server-log server.log --output replay.json
```

The client verifies corpus and fixture hashes, occupancy, reuse, exact generation lengths and feature controls. To reproduce campaign qualification, separately monitor per-GPU VRAM free, Radeon requested/resident memory, process and system memory, and swap through the entire replay. Inspect tensor and graph placement at load, stop at the recorded floors, and run in isolation with the documented cooldown. The replay client measures the workload and leaves resource guard enforcement to the operator. [Methodology](methodology.md)

For the later measurements, use the full build-prefixed ID from the [follow-up configuration index](../data/follow-up/results/README.md). Place both numbered Qwen4 GGUF shards in the same directory and pass shard 1 as `--target`. The client reproduces the extended pinned token stream on allocations above 256K. Follow-up replay covers the performance workload and its built-in controls. Separate resource monitors and production checks are needed to reproduce historical qualification.

## Model sources

The metadata records exact filenames, byte sizes and available asset fingerprints. Obtain the files from their publishers under the applicable terms.

| Artifact family | Publishers |
| --- | --- |
| Qwen3.8 27B | [Unsloth](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF), [RVN / 0bserverx](https://huggingface.co/0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF), [OrcaRouter](https://huggingface.co/orcarouter/Qwen3.8-27B-Uncensored-GGUF) |
| Inkling 2 Mini | [Unsloth](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF), [AtomicChat](https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF), [OrcaRouter](https://huggingface.co/orcarouter/Inkling-2-Mini-abliterated-GGUF), [Unbound v3.1](https://huggingface.co/nokeepai/Inkling-2-Mini-Unbound-GGUF/tree/v3.1) |
| Qwen4-35B-A3B · UD-IQ4_NL | [Unsloth](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) |
| Cyber Tiel Coder 35B-A3B | [peculiar-ragdoll](https://huggingface.co/peculiar-ragdoll/Cyber-Tiel-Coder-35B-A3B-GGUF-MTP) |

The repository license covers original publication material. The replay assembles MIT-licensed upstream source text locally at the recorded revision. Model, projector, and draft weights are obtained separately. [Publication license](../../../LICENSE) · [Upstream license](https://github.com/ggml-org/llama.cpp/blob/51b2562cd0db941d14dd58b39ccdd84c3ecd1086/LICENSE)
