"""Offline publication of service workloads and two-depth diagnostics."""

import csv
import io
import re
from html import escape
from statistics import median


def check_trace(row, seen):
    for key in ("result_sha256", "telemetry_sha256", "log_sha256"):
        assert re.fullmatch("[a-f0-9]{64}", row[key])
        assert row[key] not in seen
        seen.add(row[key])
    assert row["samples"] > 0
    assert "capacity_eligible" not in row and "evidence" not in row


def check_timing(q):
    assert q["prompt_n"] > 0 and q["cache_n"] >= 0 and q["prompt_ms"] > 0
    assert q["predicted_n"] > 0 and q["predicted_ms"] > 0
    if "draft_n" in q or "draft_n_accepted" in q:
        assert 0 <= q["draft_n_accepted"] <= q["draft_n"]


def verify_service(data, index, seen):
    parallel, switching = data["parallel"], data["switching"]
    assert parallel.keys().isdisjoint(switching)
    assert len(parallel) == 45 and len(switching) == 8
    assert sum(r["pilot"] for r in parallel.values()) == 2
    for name, row in (parallel | switching).items():
        check_trace(row, seen)
        layout = index[row["layout"]]
        assert layout["full"] and row["requested"] == layout["context"]
        slots, pool = row["slots"], row["pool"]
        assert slots >= 1 and len(row["allocations"]) == 2
        assert row["organization"] in {"Fixed", "Unified"}
        streams = slots if row["organization"] == "Fixed" else 1
        partition = ((row["requested"] // streams + 255) // 256) * 256
        assert pool == partition * streams
        assert 0 <= row["cache_peak"] <= row["ram_limit"]
        if not row["ram_limit"]:
            assert not (row["idle"] or row["saves"] or row["restores"])
        assert all(g["target"]["kv"] > 0 for g in row["allocations"])
        if name == "q4-hip-mtp-unified-ram-4":
            assert row["outcome"] == "draft allocation failed" and not row["requests"]
            assert row["ceiling"] is None and row["min_free_work"] is None
            assert row["failed_draft_compute_mib"] > 0 and "compute" not in row["allocations"][1]["draft"]
            continue
        assert row["outcome"] == "completed" and min(row["min_free_work"]) > 0
        assert row["ceiling"] == (4096 if name.endswith("-cap") else partition)
        assert re.fullmatch("[a-f0-9]{64}", row["api_sha256"])
        for task, q in row["requests"].items():
            assert q["seconds"] > 0 and (q["ttft"] is None or 0 < q["ttft"] <= q["seconds"])
            if "error" in q:
                assert (task.startswith("slot-cap-") and q["error"] == 400) or (
                    task.startswith("greater-than-pool-") and q["error"] == 500
                )
                assert "predicted_n" not in q
            elif q.get("cancelled"):
                assert task == "cancel"
            else:
                check_timing(q)
                assert q["input"] is None or q["input"] == q["cache_n"] + q["prompt_n"]
                assert 0 <= q["slot"] < slots and q["predicted_n"] <= q["limit"]
            if name in switching:
                assert slots == 1 and q["key"] and row["idle_saves"] == 0
        for q in row.get("chat", {}).values():
            check_timing(q)
            assert q["exact"]
        for cohort in row.get("cohorts", {}).values():
            assert cohort["seconds"] >= max(row["requests"][k]["seconds"] for k in cohort["members"])
        for d in row.get("disk", []):
            assert d["seconds"] > 0 and d["bytes"] > 0 and d["positions"] > 0
    assert sum(len(r["requests"]) for r in parallel.values()) == 408
    assert sum(len(r.get("cohorts", {})) for r in parallel.values()) == 96
    assert sum(q.get("error") == 400 for r in parallel.values() for q in r["requests"].values()) == 2
    for name in ("q38-hip-fixed-ram-2", "q38-hip-unified-ram-2-revised"):
        case = parallel[name]
        assert (case["after_B"]["occupied"][0] > 0) == (case["organization"] == "Fixed")
    for r in switching.values():
        assert r["restores"] == sum("ram_load_ms" in q for q in r["requests"].values())
        assert r["saves"] == sum("ram_save_ms" in q for q in r["requests"].values())
        if "disk" in r:
            save, restore = r["disk"]
            assert save["action"] == "save" and restore["action"] == "restore"
            assert save["bytes"] == restore["bytes"] and save["positions"] == restore["positions"]
    assert sum(len(r.get("chat", {})) for r in parallel.values()) == 28
    assert sum(len(r["requests"]) for r in switching.values()) == 76
    assert sum(not q["plain"] for r in switching.values() for q in r["requests"].values()) == 4
    stress = parallel["q4-vk-unified-ram-2"]["requests"]
    assert sum(q.get("error") == 500 for q in stress.values()) == 2
    assert stress["after-pool-exhaustion"]["exact"]


def cohorts(parallel):
    """Match the same request bodies on the same server. Exclude legacy stop-string pilots."""
    result = {}
    for name, r in parallel.items():
        groups = r.get("cohorts", {})
        if r["pilot"] or "equal-sequential" not in groups:
            continue
        pair = {}
        for mode in ("sequential", "parallel"):
            c = groups["equal-" + mode]
            req = [r["requests"][i] for i in c["members"]]
            assert all(q["prompt_n"] == 768 and q["predicted_n"] == 72 and not q["reuse"] for q in req)
            hashes = [q["request_sha256"] for q in req]
            assert 2 <= len(hashes) <= 4 and len(set(hashes)) == len(hashes)
            assert all(re.fullmatch("[a-f0-9]{64}", digest) for digest in hashes)
            if mode == "sequential":
                baseline = hashes
            else:
                assert hashes == baseline
            total = sum(q["predicted_n"] for q in req)
            pair[mode] = {
                "tasks": len(req),
                "wall_s": c["seconds"],
                "median_ttft_s": median(q["ttft"] for q in req),
                "median_latency_s": median(q["seconds"] for q in req),
                "output": total,
                "aggregate_tps": total / c["seconds"],
                "median_native_tps": median(1000 * (q["predicted_n"] - 1) / q["predicted_ms"] for q in req),
                "accepted": sum(q.get("draft_n_accepted", 0) for q in req),
                "proposed": sum(q.get("draft_n", 0) for q in req),
            }
        result[name] = pair
    return result


def export(pairs, parallel):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    fields = ["layout", "slots", "organization", "ram_limit", "continuous"]
    writer.writerow(["case", *fields, "submission", *next(iter(pairs.values()))["parallel"]])
    for name, pair in pairs.items():
        for mode, metrics in pair.items():
            writer.writerow([name, *(parallel[name][k] for k in fields), mode, *metrics.values()])
    return output.getvalue()


def diagnostics(data, assets, seen):
    arms = data["diagnostics"]
    assert set(arms) == {"HIP", "Vulkan", "HIP+CPU"}
    rates = {}
    for key, r in arms.items():
        check_trace(r, seen)
        cpu = key == "HIP+CPU"
        assert r["backend"] == key.split("+")[0]
        assert r["env"] == ({"GGML_VK_DISABLE_HOST_VISIBLE_VIDMEM": "1"} if key == "Vulkan" else {})
        assert bool(r["projector"]) == ("cpu" in r) == ("images" in r) == cpu
        assert set(r["checks"]) == ({"vision-blue", "vision-red", "reset"} if cpu else {"reset"})
        assert (r["config_id"] == arms["HIP"]["config_id"]) == (key != "Vulkan")
        if cpu:
            assert r["projector"] in assets and r["allocations"] == arms["HIP"]["allocations"]
        assert r["target"] in assets and r["schedule"] == "serial" and r["pinned"]
        for k in [
            "target",
            "units",
            "kv",
            "context",
            "batch",
            "ubatch",
            "load",
            "threads",
            "threads_batch",
            "policy_sha256",
            "workload_sha256",
        ]:
            assert r[k] == arms["HIP"][k] and (r[k] or k == "threads_batch")
        assert r["context"] == 32768 and r["gap"] == 0
        assert r["units"] == [24, 42] and r["kv"] == ["f16", "f16"]
        assert all(re.fullmatch("[a-f0-9]{64}", r[k]) for k in ("policy_sha256", "workload_sha256"))
        assert r["peak_host"] <= 16128
        assert min(r["ready"]) >= 512 and min(r["min_free_work"]) >= 400
        assert set(r["phases"]) == ({"text", "image"} if cpu else {"text"})
        for phase in r["phases"].values():
            assert 0 < phase["host"] <= r["peak_host"] + 0.06
            assert all(a + 0.01 >= b for a, b in zip(phase["free"], r["min_free_work"], strict=True))
        rates[key] = []
        for n, p in zip((8192, 24576), r["points"], strict=True):
            check_timing(p)
            assert n == p["occupied"] == p["cache_n"] and p["end"] == n + 768 <= r["context"]
            assert (p["prompt_n"], p["predicted_n"]) == (512, 256)
            assert p["prefix_ms"] > 0
            rates[key].append((512000 / p["prompt_ms"], 256000 / p["predicted_ms"]))
    assert set(data["smoke"]) == {"mtp", "dspark"}
    for mode, r in data["smoke"].items():
        check_trace(r, seen)
        assert r["spec"] == "draft-" + mode and r["slots"] == r["draft_sequences"] == 2
        assert r["pool"] == 32768 and r["slot_ceiling"] == (32768 if r["unified"] else 16384)
        assert set(r["checks"]) == {"vision-blue", "vision-red", "reset", "ticket-1", "ticket-2"}
        assert r["backend"] == ("HIP" if mode == "mtp" else "Vulkan")
        assert 0 < r["overlap_ms"] <= min(r["requests"][k]["wall_ms"] for k in ("ticket-1", "ticket-2"))
        assert r["unified"] == (mode == "mtp") and r["cache_mib"] == (16384 if mode == "mtp" else 0)
        for q in r["requests"].values():
            check_timing(q)
    for r in [arms["HIP+CPU"], *data["smoke"].values()]:
        assert set(r["images"]) == {"vision-blue", "vision-red"}
        for q in r["images"].values():
            check_timing(q)
            assert q["cache_n"] == 0 and q["embeddings"] > 0
            assert 0 < q["encode_ms"] < q["prompt_ms"] < q["wall_ms"]
    return rates


def study_tables(pairs, rates, arms):
    lines = [
        "| Case | Requests | Group s | Output/s | Native TG | TTFT s |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, label in [
        ("q38-hip-baseline-1-revised", "Qwen3.8 HIP · one slot"),
        ("q38-hip-fixed-2", "Qwen3.8 HIP · Fixed 2"),
        ("q38-hip-unified-2", "Qwen3.8 HIP · Unified 2"),
        ("q38-hip-fixed-ram-2", "Qwen3.8 HIP · Fixed 2 + RAM"),
        ("q38-hip-unified-ram-2-revised", "Qwen3.8 HIP · Unified 2 + RAM"),
        ("q38-hip-unified-4-four-equal", "Qwen3.8 HIP · Unified 4 + RAM"),
        ("q38-mtp-unified-ram-2", "Qwen3.8 HIP MTP · Unified 2 + RAM"),
        ("q4-vk-unified-ram-4", "Qwen4 Vulkan · Unified 4 + RAM"),
        ("q4-hip-mtp-unified-ram-2", "Qwen4 HIP MTP · Unified 2 + RAM"),
        ("q4-hip-mtp-fixed-4", "Qwen4 HIP MTP · Fixed 4"),
        ("q4-cpu-unified-ram-2", "Qwen4 Vulkan CPU experts · Unified 2 + RAM"),
    ]:
        a, b = pairs[name]["sequential"], pairs[name]["parallel"]
        cells = " | ".join(
            f"{a[k]:.2f} → {b[k]:.2f}"
            for k in ("wall_s", "aggregate_tps", "median_native_tps", "median_ttft_s")
        )
        lines.append(f"| {label} | {a['tasks']} | {cells} |")
    vision = [
        "| Arm in run order | Local PP / TG at 8,192 | At 24,576 | Text free RTX / RX | Text host | Whole job host |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name in ("HIP", "Vulkan", "HIP+CPU"):
        r = arms[name]
        text = r["phases"]["text"]
        cells = " | ".join(f"{pp:.2f} / {tg:.2f}" for pp, tg in rates[name])
        free = " / ".join(f"{v:,.2f}" for v in text["free"])
        vision.append(f"| {name} | {cells} | {free} | {text['host']:,.1f} | {r['peak_host']:,.2f} |")
    vision += [
        "",
        "| Change relative to reference | Occupied | Δ PP (tokens/s) | Δ TG (tokens/s) |",
        "|---|---:|---:|---:|",
    ]
    for key, ref in [("HIP", "Vulkan"), ("HIP+CPU", "HIP")]:
        for n, measured, base in zip((8192, 24576), rates[key], rates[ref], strict=True):
            cells = " | ".join(f"{v - u:+.2f} ({100 * (v - u) / u:+.2f}%)" for u, v in zip(base, measured))
            vision.append(f"| {key} relative to {ref} | {n:,} | {cells} |")
    return lines, vision


def view(title, description, labels, panels, names):
    return {
        "title": title,
        "description": description,
        "labels": labels,
        "panels": panels,
        "sources": names,
    }


def charts(service, vision, pairs, rates, index):
    parallel = service["parallel"]
    groups = {"Parallel": [], "Slot memory": [], "Session cache": [], "CPU Vision": []}
    first = "q38-hip-unified-4-four-equal"
    for name in sorted(pairs, key=lambda k: k != first):
        pair = pairs[name]
        r = parallel[name]
        layout = index[r["layout"]]
        model = "Qwen4" if layout["family"] == "qwen4" else "Qwen3.8"
        mode = " MTP" if layout["spec"] else " CPU experts" if layout["cpu_experts"] else ""
        tasks = pair["parallel"]["tasks"]
        title = f"{model} {layout['backend']}{mode} · {r['organization']} × {r['slots']} · {tasks} requests"
        if r["ram_limit"]:
            title += f" · {r['ram_limit']:,} MiB RAM"
        if not r["continuous"]:
            title += " · batching off"
        panels = {
            label: [pair[m][key] for m in ("sequential", "parallel")]
            for key, label in [
                ("wall_s", "Group completion · s"),
                ("aggregate_tps", "Output over wall · tokens/s"),
                ("median_native_tps", "Median native TG · tokens/s"),
                ("median_ttft_s", "Median first text · s"),
            ]
        }
        groups["Parallel"].append(
            view(
                title,
                f"Pool {r['pool']:,} · ceiling {r['ceiling']:,} per slot. Each request processes 768 positions and generates 72 tokens. With only one slot the server queues simultaneous submissions. Native TG uses 71 intervals. Group rate includes prefill.",
                ["Sequential", "Simultaneous"],
                panels,
                [name],
            )
        )
    for title, names, labels in [
        (
            "Qwen3.8 HIP text · 242,688 positions",
            [
                "q38-hip-baseline-1-revised",
                "q38-hip-fixed-2",
                "q38-hip-fixed-4",
                "q38-hip-unified-2",
                "q38-hip-unified-4",
            ],
            ["Fixed × 1", "Fixed × 2", "Fixed × 4", "Unified × 2", "Unified × 4"],
        ),
        (
            "Qwen4 HIP MTP · 165,888 positions",
            [
                "q4-hip-mtp-baseline-1",
                "q4-hip-mtp-fixed-2",
                "q4-hip-mtp-fixed-4",
                "q4-hip-mtp-unified-ram-2",
                "q4-hip-mtp-unified-ram-4",
            ],
            ["Fixed × 1", "Fixed × 2", "Fixed × 4", "Unified × 2", "Unified × 4*"],
        ),
    ]:
        cases = [parallel[n] for n in names]
        panels = {
            label: [sum(d["target"][key] for d in c["allocations"]) for c in cases]
            for key, label in [("kv", "Target attention KV · MiB"), ("rs", "Target recurrent state · MiB")]
        }
        panels["Radeon target compute · MiB"] = [c["allocations"][1]["target"]["compute"] for c in cases]
        note = "Target KV and recurrent state sum both GPUs. Index and draft KV are separate. "
        if cases[-1]["min_free_work"] is None:
            panels["Radeon draft compute request · MiB"] = [
                c.get("failed_draft_compute_mib") or c["allocations"][1]["draft"]["compute"] for c in cases
            ]
            note += "Both Unified runs enabled RAM caching. *Four Unified slots failed at the draft request shown. No work sample."
        else:
            panels["Radeon minimum free · MiB"] = [c["min_free_work"][1] for c in cases]
            note += "RAM cache off. Free memory is device-wide during work."
        groups["Slot memory"].append(view(title, note, labels, panels, names))
    for name, r in sorted(service["switching"].items(), key=lambda x: x[0] != "q4-text-fixed-ram-deep"):
        labels = [
            "A cold",
            "A append",
            "B cold",
            "A after B",
            "B after A",
            "C cold",
            "A after B, C",
            "C after A",
        ]
        turns = [
            r["requests"][k]
            for k in (
                "A-cold",
                "A-resident-append",
                "B-cold",
                "A-after-B",
                "B-after-A",
                "C-cold",
                "A-after-B-C",
                "C-after-A",
            )
        ]
        panels = {
            label: [q[key] for q in turns]
            for key, label in [
                ("ttft", "First text · s"),
                ("seconds", "Request wall · s"),
                ("cache_n", "Cached positions"),
                ("prompt_n", "Evaluated positions"),
            ]
        }
        model = {"733d8c8d": "Qwen3.8 HIP", "9a450aab": "Qwen4 Vulkan", "c29ed35c": "Qwen4 HIP MTP"}[
            r["layout"]
        ]
        groups["Session cache"].append(
            view(
                f"{model} · {r['organization']} · RAM {r['ram_limit']:,} MiB · idle {'on' if r['idle'] else 'off'}",
                f"One slot · {r['pool']:,} allocated. A grows by eight positions on append. B and C return unchanged. Serialized cache peak {r['cache_peak']:,.1f} MiB, {r['evictions']} oldest entries evicted. Times include any automatic saves and loads.",
                labels,
                panels,
                [name],
            )
        )
    arms = vision["diagnostics"]
    keys = ["HIP", "HIP+CPU", "Vulkan"]
    for i, depth in enumerate((8192, 24576)):
        groups["CPU Vision"].append(
            view(
                f"Qwen3.8 F16 · {depth:,} occupied",
                "32K diagnostic · 24:42 split. Compare CPU BF16 attachment with bare HIP. Compare backends with the two bare arms. One sample per point, text only. Memory spans both timed builds and probes.",
                ["HIP", "HIP + CPU", "Vulkan"],
                {
                    "Local PP · tokens/s": [rates[k][i][0] for k in keys],
                    "Generation · tokens/s": [rates[k][i][1] for k in keys],
                    "Peak mandatory host · MiB": [arms[k]["phases"]["text"]["host"] for k in keys],
                    "Radeon minimum free · MiB": [arms[k]["phases"]["text"]["free"][1] for k in keys],
                },
                keys,
            )
        )
    for key, label in [
        ("HIP+CPU", "Qwen3.8 HIP · diagnostic"),
        ("mtp", "Qwen4 nokeepai HIP MTP · smoke"),
        ("dspark", "Inkling Vulkan DSpark · smoke"),
    ]:
        r = (arms | vision["smoke"])[key]
        images = [r["images"][k] for k in ("vision-blue", "vision-red")]
        groups["CPU Vision"].append(
            view(
                label + " · cold images",
                "32K only. Dispatch to embeddings includes scheduling and excludes prior preprocessing. Native prompt time includes encoding. Intervals overlap. Different models, towers and reply lengths prevent speed rankings.",
                ["Blue", "Red"],
                {
                    title: [q[k] for q in images]
                    for title, k in [
                        ("Dispatch to embeddings · ms", "encode_ms"),
                        ("Native prompt · ms", "prompt_ms"),
                        ("Request wall · ms", "wall_ms"),
                        ("Generated tokens", "predicted_n"),
                    ]
                },
                [key],
            )
        )
    return groups


def figure(title, subtitle, plot):
    """Four zero-based panels with direct labels, using the explorer's series."""
    labels = plot["labels"]
    height = 72 + len(labels) * 30
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {90 + 2 * height}" font-family="sans-serif" font-size="15" fill="#192943">',
        '<rect width="100%" height="100%" rx="12" fill="#f7fafc"/>',
        f'<text x="24" y="34" font-weight="bold" font-size="20">{escape(title)}</text>',
        f'<text x="24" y="60">{escape(subtitle)}</text>',
    ]
    for i, (label, values) in enumerate(plot["panels"].items()):
        x = 24 + 470 * (i % 2)
        y = 100 + height * (i // 2)
        svg.append(f'<text x="{x}" y="{y}" font-weight="bold">{escape(label)}</text>')
        for j, (key, value) in enumerate(zip(labels, values, strict=True)):
            y += 30
            width = 216 * value / max(values)
            number = f"{value:,}" if label.endswith("positions") else f"{value:,.2f}"
            color = ("#126e83", "#b34021", "#58629e", "#385587", "#775889")[j % 5]
            svg.extend(
                [
                    f'<text x="{x}" y="{y}">{escape(key)}</text>',
                    f'<rect x="{x + 128}" y="{y - 13}" width="{width:.2f}" height="15" rx="2" fill="{color}"/>',
                    f'<text x="{x + 431}" y="{y}" text-anchor="end">{number}</text>',
                ]
            )
    return "\n".join(svg + ["</svg>", ""])


def publish(service, vision, index, assets, section):
    seen = {r["receipt_sha256"] for r in index.values()}
    assert service["build"] == vision["build"] == 13319
    assert service["artifact_sha256"] == vision["artifact_sha256"] == index["733d8c8d"]["artifact_sha256"]
    verify_service(service, index, seen)
    pairs = cohorts(service["parallel"])
    assert len(pairs) == 30
    rates = diagnostics(vision, assets, seen)
    lines, contrast = study_tables(pairs, rates, vision["diagnostics"])
    plots = charts(service, vision, pairs, rates, index)
    return plots, {
        "SERVING.md": section("SERVING.md", "cohorts", lines),
        "CPU-VISION.md": section("CPU-VISION.md", "diagnostics", contrast),
        "data/cohorts.csv": export(pairs, service["parallel"]),
        "results/parallel.svg": figure(
            "Qwen3.8 HIP · four requests on four Unified slots",
            "242,688 shared positions · 16 GiB RAM limit · 768 in and 72 out per request",
            plots["Parallel"][0],
        ),
        "results/switching.svg": figure(
            "Qwen4 Vulkan · alternating three sessions on one Fixed slot",
            "169,984 allocated · 16 GiB RAM limit · idle caching off · A grows by eight positions on append",
            plots["Session cache"][0],
        ),
        "results/slots.svg": figure(
            "Qwen3.8 HIP · one pool budget, different slot costs",
            "242,688 total positions · RAM cache off · target KV and recurrent state sum both GPUs",
            plots["Slot memory"][0],
        ),
        "results/cpu-vision.svg": figure(
            "Qwen3.8 · CPU projector on HIP and bare backend controls",
            "32,768 allocated · rates at 24,576 occupied · memory across timed text phases",
            plots["CPU Vision"][1],
        ),
    }
