# Reproduction and measurement

## Build and select devices

Build the exact revision with CUDA and Vulkan development dependencies installed. The reference build used native CPU tuning, OpenMP, static backends and CUDA graphs. Use each CSV row’s commit for historical reproduction. The build below omits the optional UI, which the API measurements do not need.

```bash
git clone https://github.com/ggml-org/llama.cpp.git
cd llama.cpp
git checkout 779b413a673d8c05b3be7c7108bf5d5e45841f9b
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DGGML_NATIVE=ON -DGGML_OPENMP=ON -DGGML_CUDA=ON -DGGML_CUDA_GRAPHS=ON -DGGML_VULKAN=ON \
  -DGGML_BACKEND_DL=OFF -DBUILD_SHARED_LIBS=OFF -DCMAKE_CUDA_ARCHITECTURES=89-real \
  -DLLAMA_BUILD_UI=OFF
cmake --build build --target llama-server llama-bench
export LC_ALL=C CUDA_DEVICE_ORDER=PCI_BUS_ID
unset GGML_VK_ALLOW_GRAPHICS_QUEUE GGML_VK_MAX_NODES_PER_SUBMIT
SERVER=./build/bin/llama-server
"$SERVER" --version
"$SERVER" --list-devices
```

Set `CUDA` and `RADV` to the reported CUDA RTX and Vulkan RX 6900 XT device names, then set `MODEL` to the exact GGUF path. Keep shader and CUDA caches in a consistent warm/cold state across arms. For isolated caches, set `MESA_SHADER_CACHE_DIR` and `CUDA_CACHE_PATH` to writable experiment directories. [Pinned build documentation](https://github.com/ggml-org/llama.cpp/blob/779b413a673d8c05b3be7c7108bf5d5e45841f9b/docs/build.md)

## 32K server commands

Run one server at a time. Both commands use GPU layer offload, one slot, F16 KV and Flash Attention. For the b12881 cold Qwen Unsloth A32 replay, the original command omitted explicit `--jinja`. The two derivative targets used it.

```bash
# Qwen text
"$SERVER" --offline -m "$MODEL" -dev "$CUDA,$RADV" -ngl 99 \
  --fit off -sm layer -ts 36,64 -t 6 -b 512 -ub 256 -fa on \
  -ctk f16 -ctv f16 -c 32768 -np 1 --cache-ram 0 \
  --no-warmup --no-context-shift --no-mmproj --spec-type none \
  -lv 4 --host 127.0.0.1 --port 8080

# Inkling text
"$SERVER" --offline -m "$MODEL" -dev "$CUDA,$RADV" -ngl all \
  --fit off -sm layer -ts 6,43 -t 6 -tb 6 -b 1024 -ub 256 -fa on \
  -ctk f16 -ctv f16 -c 32768 -np 1 --cache-ram 0 \
  --jinja --chat-template-kwargs '{"reasoning_effort":"none"}' \
  --no-mmproj --spec-type none -lv 4 --host 127.0.0.1 --port 8080
```

Use the [Qwen](qwen.md) and [Inkling](inkling.md) flag changes for other modes. In the later Inkling B-series screens, also use `--no-warmup --no-context-shift`. The earlier populated Inkling matrix and these later screens used different fixture/session controls. Keep the results in their respective cohorts.

## Requests and checks

Use a fresh single-slot server per measured arm. Wait for readiness and record startup time separately. Submit the same tokenized prompt within each pair. A practical stand-in for the original recall workload is a synthetic inventory with a unique key near the start, filler to roughly 80% of the slot, and a final request for the key and a fixed-format response. Tune the length using the server tokenizer and account for chat-template tokens. For Qwen analysis use a deterministic technical prompt and stable output budget. The checked-in data records timings and token counts. The original prompt corpus and complete API payloads remain private, so new fixtures reproduce the method and operating points.

```bash
# prompt.txt contains your synthetic fixture.
jq -n --rawfile prompt prompt.txt '{
  messages: [{role:"user", content:$prompt}],
  temperature: 0, seed: 731, max_tokens: 768, cache_prompt: false,
  stream: true, stream_options: {include_usage:true}
}' > request.json
curl --fail-with-body --no-buffer --max-time 1200 \
  -H 'Content-Type: application/json' --data-binary @request.json \
  http://127.0.0.1:8080/v1/chat/completions
```

Timestamp request send, first visible content and stream completion with a monotonic clock. Capture server timings and record PP, TG, actual prompt and output evaluations, slot reuse, stop reason, draft proposals/accepts and minimum per-card free VRAM. Separate first visible content from first reasoning token. Check recalled content, output length and format, and reset with an unrelated prompt. For cache testing, switch `cache_prompt` on, reuse the prefix with a changed suffix and verify the actual reused position count. For vision, supply a small image via the chat API and swap the color between requests to test grounding.

The research serialized GPU steps with at least 60 seconds between them. For close decisions, alternate the arms, repeat independently and retain per-run variability. Greedy equality is fixture-specific. Throughput comparisons with different reasoning lengths, caps, KV or workload need that context. Synthetic `llama-bench` PP/TG and failed diagnostic requests belong outside the primary serving table. [Pinned server API](https://github.com/ggml-org/llama.cpp/tree/779b413a673d8c05b3be7c7108bf5d5e45841f9b/tools/server)

## DSpark and engine comparison fixtures

The populated DSpark and engine comparisons used a deterministic 48-line recall task at temperature 0 and seed 731. Pad the inventory with tokenized filler to about 80% of the slot, reserving room for template overhead and output. Ask for the key or the right-hand rectangle’s color followed by the numbers 1 through 48, each on its own line. The engine comparison used a 768-token output limit. Use `chat_template_kwargs` with `enable_thinking: false` for Qwen or `reasoning_effort: "none"` for Inkling. Inkling can still emit reasoning. For the cached text arm, repeat the same prompt with `cache_prompt: true`. For vision, use a contrasting image in a fresh request. The final unrelated reset must return exactly `PONG`.

Report actual prompt and output evaluations from server timings. The shorter Qwen image pilot used 5,120 occupied positions. Compare nominal split and observed placement independently across engines. Record target, KV, draft and projector buffer sizes and verify layer placement. The newer residency screen disqualified arms with an active Radeon requested-minus-resident gap or server swap, even when the answer was correct.
