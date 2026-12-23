"""Check the public benchmark dataset and regenerate public tables and curves."""

import argparse
import csv
import io
import json
import math
import re
from pathlib import Path

import studies

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = {
    "qwen4": "Qwen4-35B-A3B",
    "cyber-tiel-35b-a3b": "Cyber Tiel Coder 35B-A3B",
    "qwen3.8-27b": "Qwen3.8-27B",
    "inkling-2-mini": "Inkling 2 Mini",
}


def load(name):
    return json.loads((ROOT / f"data/{name}.json").read_text())


def verify(row, full):
    evidence = row["evidence"]
    assert evidence in (
        {"qualified", "control", "research", "frontier", "diagnostic"} if full else {"preliminary"}
    )
    assert row["capacity_eligible"] is (evidence in {"qualified", "frontier"} and row["role"] != "control")
    if evidence in {"diagnostic", "control"}:
        assert row["role"] == "control"
    if evidence == "diagnostic":
        assert row["evidence_note"]
    assert row["family"] in FAMILIES
    assert row["role"] in {"selected", "additional", "control"}
    assert re.fullmatch("[a-f0-9]{16}", row["config_id"])
    for digest in [row["receipt_sha256"], row["artifact_sha256"]]:
        assert digest is None or re.fullmatch("[0-9a-f]{64}", digest)
    assert row["receipt_sha256"] and row["build"] > 0
    assert re.fullmatch("CUDA[0-9]+", row["devices"]["rtx4060"])
    alias = {"Vulkan": "Vulkan", "HIP": "ROCm"}[row["backend"]]
    assert re.fullmatch(alias + "[0-9]+", row["devices"]["rx6900xt"])
    assert row["env"] == ({"GGML_VK_DISABLE_HOST_VISIBLE_VIDMEM": "1"} if alias == "Vulkan" else {})
    assert len(row["units"]) == 2 and min(row["units"]) > 0
    assert (
        sum(row["units"])
        == {"qwen4": 42, "cyber-tiel-35b-a3b": 42, "inkling-2-mini": 49, "qwen3.8-27b": 66}[row["family"]]
    )
    cpu = row["cpu_experts"]
    assert cpu == sorted(set(cpu)) and (
        not cpu or (row["family"] in {"qwen4", "cyber-tiel-35b-a3b"} and min(cpu) >= 0 and max(cpu) < 40)
    )
    assert len(row["kv"]) == 2 and set(row["kv"]) <= {"f16", "q8_0"}
    assert "target" in row["assets"]
    if row["vision"]:
        assert "projector" in row["assets"] and row["vision"]["device"] in row["devices"]
    if row["spec"]:
        assert row["spec"]["kv"] == row["kv"] and row["spec"]["n_max"] > 0
        assert ("device" in row["spec"]) == ("drafter" in row["assets"])
    for gpu in row["devices"]:
        assert (
            row["allocations"][gpu]["kv"] > 0 and row["min_free_work"][gpu] + 0.0051 >= row["min_free"][gpu]
        )
    n = row["context"]
    assert n % 256 == 0 and n <= row["native_context"]
    depths = {"initial": 8192}
    if full:
        if n >= 65536:
            depths["quarter"] = n // 4
        percent = next(p for k, p in [(160, 95), (128, 94), (96, 92), (64, 90), (0, 85)] if n >= k * 1024)
        depths.update(mid=n // 2, three_quarters=3 * n // 4, near=min(n - 4096, n * percent // 100))
        assert {"earlier-key-selection", "numeric-list", "recent-code-branch"} <= set(row["checks"])
    else:
        assert min(row["min_free_ready"].values()) >= 512
    assert [(p["label"], p["occupied"]) for p in row["points"]] == list(depths.items())
    assert min(row["min_free"].values()) >= 400 and row["max_active_gap"]["rx6900xt"] == 0
    assert row["peak_mandatory_mib"] <= 16128 and row["min_available_mib"] >= 16384
    assert row["pipeline"] != row["pin_output"]
    assert bool(row["vision"]) == ("vision" in row["feature"])
    assert bool(row["spec"]) == ("spec" in row["feature"])
    if row["validation"] == "chat-final-v2":
        assert "reset" in row["checks"]
        if row["vision"]:
            assert {"vision-red", "vision-blue"} <= set(row["checks"])
    previous = None
    for p in row["points"]:
        if previous is not None:
            assert p["prefix"]["start"] == previous
        else:
            assert bool(p["prefix"]["start"]) == bool(row["vision"])
        previous = p["occupied"]
        assert p["generation_end"] == p["occupied"] + 768 <= n
        assert p["local_pp"] == 512000 / p["prompt_ms"] > 0
        assert p["tg"] == 256000 / p["generation_ms"] > 0
        z = p["prefix"]
        assert z["end"] == p["occupied"] and z["end"] - z["start"] == z["newly_processed"] > 0
        assert math.isclose(z["pp"], 1000 * z["newly_processed"] / z["prompt_ms"])
        d = p["drafts"]
        assert bool(d) == bool(row["spec"])
        if d:
            assert 0 <= d["accepted"] <= d["proposed"] and d["fraction"] == d["accepted"] / d["proposed"]
    if row["spec"]:
        assert sum(p["drafts"]["accepted"] for p in row["points"]) > 0


def mode(r):
    draft = (r["spec"] or {}).get("type", "").removeprefix("draft-")
    return (
        "+".join(
            filter(
                None,
                [
                    {"mtp": "MTP", "dspark": "DSpark", "dflash2": "DFlash2", "": ""}[draft],
                    "vision" if r["vision"] else "",
                ],
            )
        )
        or "text"
    )


def table(title, rows, full):
    intro = (
        "Completed full measurements. Rates are local PP / TG in tokens/s at 75% and near capacity. "
        "Depth precedes the final 512 + 256 pair. A star marks a separately measured alternative."
        if full
        else "Initial probes only. All started at 8,192 and ended at 8,960. No deep rates or full qualification."
    )
    lines = [
        f"# {title}",
        "",
        intro,
        "",
        ("Cuts and minimum free MiB use RTX / Radeon order. CPU lists routed block IDs. Host is peak mandatory MiB. "
        "KV is key/value. Selected denotes the Qwen comparison sample. Additional includes independent alternatives. Control marks focused tests. Only rows marked ✓ enter the [capacity selection](../METHOD.md#evidence-classes). "
        "[Method and file keys](../METHOD.md) · [Findings](../FINDINGS.md)"),
        "",
    ]
    if any(r["model"] == "qwen4-nokeepai-iq4-xs" for r in rows):
        lines += [
            "nokeepai uses an earlier first shard on Vulkan and v1.4 on HIP. Compare them as different weights.",
            "",
        ]
    for model in sorted({r["model"] for r in rows}):
        group = [r for r in rows if r["model"] == model]
        lines += [
            f"## {model} · {group[0]['quant']}",
            "",
            "| ID | Radeon / build | Role | Evidence | Mode | K/V | Positions | Cut | CPU | Projector | Free | Host |"
            + (" 75% | Near depth | Near PP / TG |" if full else " Initial PP / TG |"),
            "|" + "---|" * (15 if full else 13),
        ]
        for r in sorted(group, key=lambda x: (x["feature"], x["context"], x["kv"], x["alternative"])):
            free = r["min_free"]
            cells = [
                r["config_id"][:8] + (" ★" if r["alternative"] else ""),
                f"{r['backend']} b{r['build']}",
                r["role"],
                r["evidence"] + (" ✓" if r["capacity_eligible"] else ""),
                mode(r),
                "/".join(r["kv"]),
                f"{r['context']:,}",
                ":".join(map(str, r["units"])),
                ", ".join(map(str, r["cpu_experts"])) or "–",
                (r["vision"] or {}).get("device", "–"),
                f"{free['rtx4060']:.0f}/{free['rx6900xt']:.0f}",
                f"{r['peak_mandatory_mib']:.0f}",
            ]
            if full:
                a, b = r["points"][-2:]
                cells += [rates(a), f"{b['occupied']:,}", rates(b)]
            else:
                cells.append(rates(r["points"][0]))
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines)


def rates(p):
    return f"{p['local_pp']:.2f} / {p['tg']:.2f}"


def export(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(
        ["id", "model", "quant", "feature", "backend", "build", "role", "evidence", "capacity_eligible", "draft", "k", "v", "allocated", "cut", "cpu_blocks", "projector", "alternative", "checkpoint", "occupied", "end", "pp_ms", "tg_ms", "local_pp", "tg", "proposed", "accepted", "prefix_start", "prefix_count", "prefix_ms", "prefix_pp"]
    )
    for r in rows:
        for p in r["points"]:
            d = p["drafts"] or {}
            writer.writerow(
                [
                    r["config_id"],
                    r["model"],
                    r["quant"],
                    r["feature"],
                    r["backend"],
                    r["build"],
                    r["role"],
                    r["evidence"],
                    r["capacity_eligible"],
                    (r["spec"] or {}).get("type"),
                    *r["kv"],
                    r["context"],
                    "/".join(map(str, r["units"])),
                    " ".join(map(str, r["cpu_experts"])),
                    (r["vision"] or {}).get("device"),
                    r["alternative"],
                    p["label"],
                    p["occupied"],
                    p["generation_end"],
                    p["prompt_ms"],
                    p["generation_ms"],
                    p["local_pp"],
                    p["tg"],
                    d.get("proposed"),
                    d.get("accepted"),
                    *(p["prefix"][k] for k in ("start", "newly_processed", "prompt_ms", "pp")),
                ]
            )
    return buf.getvalue()


def chart(rows, title, series, limit_pp, limit_tg, span):
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 375" font-family="sans-serif" font-size="15" fill="#192943">',
        '<rect width="100%" height="100%" rx="12" fill="#f7fafc"/>',
        f'<text x="30" y="34" font-size="20" font-weight="bold">{title}</text>',
    ]
    for offset, metric, limit, axis_title in [
        (65, "local_pp", limit_pp, "Local prompt processing"),
        (535, "tg", limit_tg, "Token generation"),
    ]:
        svg.append(f'<text x="{offset}" y="83">{axis_title} · tokens/s</text>')
        for i in range(6):
            y = 300 - i * 40
            svg += [
                f'<path d="M{offset} {y}h390" stroke="#cfdae5"/>',
                f'<text x="{offset - 9}" y="{y + 5}" text-anchor="end">{limit * i // 5}</text>',
            ]
        for k in range(0, span + 1, span // 4):
            svg.append(f'<text x="{offset + k * 390 / span}" y="324" text-anchor="middle">{k}K</text>')
        for prefix, color, label, left in series:
            row = next(r for r in rows if r["config_id"].startswith(prefix))
            if metric == "tg":
                svg.append(
                    f'<circle cx="{left}" cy="28" r="5" fill="{color}"/><text x="{left + 12}" y="34">{label}</text>'
                )
            coords = []
            for p in row["points"]:
                x = offset + 390 * p["occupied"] / (1024 * span)
                y = 300 - 200 * p[metric] / limit
                coords.append(f"{x:.2f},{y:.2f}")
                svg.append(
                    f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="{color}"><title>{p["occupied"]:,} · {p[metric]:.2f}</title></circle>'
                )
            svg.append(
                f'<polyline points="{" ".join(coords)}" fill="none" stroke="{color}" stroke-width="2.5" stroke-dasharray="{7 if left > 700 else 0}"/>'
            )
    svg += [
        '<text x="480" y="357" text-anchor="middle">Occupied positions before probe · K = 1,024</text>',
        "</svg>",
    ]
    return "\n".join(svg) + "\n"


def capacity(rows):
    models = [
        ("inkling-atomicchat-iq4-xs", "Inkling · AtomicChat AD-IQ4_XS"),
        ("qwen-unsloth-iq4-xs", "Qwen3.8 · Unsloth UD-IQ4_XS"),
        ("qwen4-unsloth-iq4-xs", "Qwen4 · Unsloth UD-IQ4_XS"),
        ("cyber-tiel-q4-k-xl", "Cyber Tiel · UD-Q4_K_XL"),
    ]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 362" font-family="sans-serif" font-size="16" fill="#192943">',
        '<rect width="100%" height="100%" rx="12" fill="#f7fafc"/>',
        '<text x="24" y="35" font-size="20" font-weight="bold">Qualified text allocations · no CPU experts</text>',
        '<text x="24" y="61">b13115 Vulkan · speculation off</text>',
    ]
    for i, (v, name, color) in enumerate(
        [("f16", "F16 / F16", "#126e83"), ("q8_0", "F16 / Q8_0", "#994421")]
    ):
        x = 605 + 150 * i
        svg.append(
            f'<rect x="{x}" y="29" width="20" height="14" fill="{color}"/><text x="{x + 28}" y="42">{name}</text>'
        )
        for j, (model, label) in enumerate(models):
            r = max(
                (
                    r
                    for r in rows
                    if r["model"] == model
                    and r["feature"] == "text"
                    and not r["cpu_experts"]
                    and r["kv"] == ["f16", v]
                    and r["capacity_eligible"]
                    and r["build"] == 13115
                ),
                key=lambda r: r["context"],
            )
            n = r["context"]
            y = 87 + j * 68 + i * 24
            if i == 0:
                svg.append(f'<text x="24" y="{y + 27}">{label}</text>')
            width = n / 384
            svg.append(f'<rect x="295" y="{y}" width="{width:.2f}" height="18" rx="3" fill="{color}"/>')
            svg.append(f'<text x="{304 + width:.2f}" y="{y + 15}">{n:,}</text>')
    return "\n".join(svg + ["</svg>"]) + "\n"


def comparisons(index):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(
        ["role", "reference", "candidate", "status", "ref_evidence", "new_evidence", "model", "feature", "ref_stack", "new_stack", "ref_kv", "new_kv", "ref_allocated", "new_allocated", "same_assets", "same_build", "same_kv", "same_layout", "occupied", "ref_pp", "new_pp", "ref_tg", "new_tg", "pp_change_pct", "tg_change_pct"]
    )
    seen = set()
    with (ROOT / "data/pairs.csv").open() as source:
        for pair in csv.DictReader(source):
            ids = pair["reference"], pair["candidate"]
            assert ids not in seen and ids[0] != ids[1]
            seen.add(ids)
            a, b = (index[i] for i in ids)
            assert all(a[k] == b[k] for k in ("full", "model", "feature"))
            assert pair["role"] in {"selected", "alternative", "control"}
            if pair["role"] in {"control", "selected"}:
                assert a["role"] == b["role"] == pair["role"]
            assets = a["assets"] == b["assets"]
            assert str(assets) == pair["same_assets"]
            layout = all(a[k] == b[k] for k in ("units", "vision", "cpu_experts", "pin_output"))
            build = a["build"] == b["build"]
            if pair["role"] == "control":
                assert build and assets and layout and a["context"] == b["context"]
            x, y = ({p["occupied"]: p for p in r["points"]} for r in (a, b))
            shared = sorted(x.keys() & y.keys())
            assert len(shared) == int(pair["shared_depths"]) > 0
            for n in shared:
                pp, tg = ((x[n][m], y[n][m]) for m in ["local_pp", "tg"])
                writer.writerow(
                    [
                        pair["role"],
                        *ids,
                        "full" if a["full"] else "preliminary",
                        a["evidence"],
                        b["evidence"],
                        a["model"],
                        a["feature"],
                        *(f"{r['backend']} b{r['build']}" for r in (a, b)),
                        *("/".join(r["kv"]) for r in (a, b)),
                        a["context"],
                        b["context"],
                        assets,
                        build,
                        a["kv"] == b["kv"],
                        layout,
                        n,
                        *pp,
                        *tg,
                        *(round(100 * (v / u - 1), 4) for u, v in (pp, tg)),
                    ]
                )
    return buf.getvalue()


def summary(index):
    from collections import defaultdict
    from statistics import median

    groups = defaultdict(list)

    def label(r):
        precision = {("f16", "f16"): "F16", ("f16", "q8_0"): "mixed", ("q8_0", "q8_0"): "Q8"}
        return r["backend"] + " " + precision[tuple(r["kv"])]

    def metrics(r):
        p = r["points"][0]
        return r["context"], p["prefix"]["pp"], p["local_pp"], p["tg"]

    with (ROOT / "data/pairs.csv").open() as source:
        for pair in csv.DictReader(source):
            a, b = index[pair["reference"]], index[pair["candidate"]]
            if a["family"] == "qwen3.8-27b" and pair["role"] == "selected":
                groups[label(a) + " → " + label(b)].append(
                    [100 * (y / x - 1) for x, y in zip(metrics(a), metrics(b))]
                )
    lines = [
        "| Reference → candidate | Pairs | Allocation | Prefix PP | Local PP | TG |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, values in sorted(groups.items(), key=lambda item: (not item[0].startswith("Vulkan"), item[0])):
        rates = " | ".join(f"{median(column):+.2f}%" for column in zip(*values))
        lines.append(f"| {name} | {len(values)} | {rates} |")
    return section("BACKENDS.md", "summary", lines)


def section(path, name, lines):
    start, end = f"<!-- {name} -->", f"<!-- /{name} -->"
    before, tail = (ROOT / path).read_text().split(start)
    _, after = tail.split(end)
    return before + start + "\n" + "\n".join(lines) + "\n" + end + after


def reference(index):
    rows = list(index.values())
    lines = [
        (f"Across all releases the dataset covers **{sum(r['full'] for r in rows)} full curves**, of which "
        f"**{sum(r['evidence'] == 'qualified' for r in rows)}** match qualified profiles. "
        f"The [capacity selection](METHOD.md#evidence-classes) uses {sum(r['capacity_eligible'] for r in rows)} "
        "runs after excluding controls and adding independently measured capacity results."),
        "",
        "### GPU-resident layouts",
        "",
        ("All target layers and cache stay on the GPUs. RTX:RX counts logical split units. "
        "The † marks a capacity study result without a corresponding qualified profile."),
        "",
        "| Model · mode | Radeon | K/V | RTX:RX | Allocated | PP / TG at 8,192 | Last occupied | Last PP / TG | ID |",
        "|---|---|---|---:|---:|---:|---:|---:|---|",
    ]

    def get(key):
        r = index[key]
        assert r["capacity_eligible"] and "unsloth" in r["model"] and r["quant"] == "UD-IQ4_XS"
        return r

    def cut(r):
        return ":".join(map(str, r["units"]))

    for keys in (
        ("733d8c8d", "7983d2d9", "80786cf7", "2cd295fd"),
        ("66dda487", "5b9b6b2e", "4cf8b639", "07a3eef8"),
        ("84b909d8", "3837dd46", "c29ed35c", "971f2f32"),
    ):
        for key, feature in zip(keys, ("text", "vision", "spec", "spec+vision"), strict=True):
            r = get(key)
            assert not r["cpu_experts"] and r["feature"] == feature
            name = {"qwen4": "Qwen4", "inkling-2-mini": "Inkling", "qwen3.8-27b": "Qwen3.8"}[r["family"]]
            kv = "/".join(v.upper().removesuffix("_0") for v in r["kv"])
            near = r["points"][-1]
            note = "†" if r["evidence"] == "frontier" else ""
            lines.append(
                f"| {name} · {mode(r)}{note} | {r['backend']} | {kv} | {cut(r)} | {r['context']:,} | {rates(r['points'][0])} | {near['occupied']:,} | {rates(near)} | `{key}` |"
            )
    lines += [
        "",
        ("**When generation matters more than capacity**, consider two shorter F16/F16 layouts. "
        "At 8,192 occupied positions, "),
    ]
    for key, base, name in (
        ("c3633585", "07a3eef8", "Inkling DSpark with vision"),
        ("d63fb30a", "c29ed35c", "Qwen4 MTP"),
    ):
        r, b = get(key), get(base)
        assert r["feature"] == b["feature"] and r["kv"] == ["f16", "f16"]
        lines[-1] += (
            f"{name} on {r['backend']} (`{key}`) generated {r['points'][0]['tg']:.2f} versus {b['points'][0]['tg']:.2f} tokens/s with {r['context']:,} positions allocated. "
        )
    lines[-1] += "The Qwen4 comparison also changes backend and build."
    lines += [
        "",
        "### Qwen4 with CPU experts",
        "",
        "Only routed expert tensors move to host memory. These pairs match mode, allocation and occupied depth. The cuts, expert sets, cache and builds vary. HIP uses Q8/Q8 and Vulkan uses F16/Q8. Host is peak mandatory MiB.",
        "",
        "| Mode | Allocated | Occupied | Radeon | RTX:RX | CPU blocks | Host | PP / TG at 8,192 | PP / TG at stated depth | ID |",
        "|---|---:|---:|---|---:|---:|---:|---:|---:|---|",
    ]
    for left, right in (("f82ae28b", "98890f56"), ("e3246a08", "0fcc7160"), ("a291b09c", "8af1b3ef")):
        a, b = get(left), get(right)
        assert all(a[k] == b[k] for k in ("assets", "feature", "context"))
        assert a["points"][-1]["occupied"] == b["points"][-1]["occupied"]
        for r, backend, kv in [(a, "HIP", ["q8_0", "q8_0"]), (b, "Vulkan", ["f16", "q8_0"])]:
            assert r["cpu_experts"] and r["backend"] == backend and r["kv"] == kv
            p = r["points"][-1]
            lines.append(
                f"| {mode(r)} | {r['context']:,} | {p['occupied']:,} | {backend} | {cut(r)} | {len(r['cpu_experts'])} | {r['peak_mandatory_mib']:,.0f} | {rates(r['points'][0])} | {rates(p)} | `{r['id']}` |"
            )
    return section("README.md", "reference", lines)


def publication(q, pre):
    rows = [
        dict(r, id=r["config_id"][:8], full=full) for full, group in [(True, q), (False, pre)] for r in group
    ]
    index = {r["id"]: r for r in rows}
    plots, study_outputs = studies.publish(load("service"), load("vision"), index, load("assets"), section)
    html = (ROOT / "tools/explorer.html.in").read_text()
    for token, value in {
        "FULL_COUNT": len(q),
        "QUALIFIED_COUNT": sum(r["evidence"] == "qualified" for r in q),
        "ELIGIBLE_COUNT": sum(r["capacity_eligible"] for r in q),
        "PROBE_COUNT": len(pre),
        "PAIR_COUNT": f"{sum(len(r['points']) for r in q):,}",
        "FAMILY_COUNT": len({r["family"] for r in q}),
        "STUDY_PLACEHOLDER": plots,
        "DATA_PLACEHOLDER": rows,
        "ASSET_PLACEHOLDER": load("assets"),
    }.items():
        if isinstance(value, (list, dict)):
            value = json.dumps(value, separators=(",", ":")).replace("<", r"\u003c")
        assert token in html
        html = html.replace(token, str(value))
    assert not re.search(r"https?://|/home/|/tmp/|fetch\(", html)
    for ids in re.findall(r"'([0-9a-f]{8}(?: [0-9a-f]{8})+)'", html):
        assert all(index[i]["full"] for i in ids.split())
    series = [("429ff4b2", "#126e83", "Vulkan", 620), ("21dddc5c", "#b34021", "HIP", 775)]
    return {
        **study_outputs,
        "BACKENDS.md": summary(index),
        "README.md": reference(index),
        "data/matched.csv": comparisons(index),
        "results/qwen4-depth.svg": chart(
            q, "Qwen4 35B-A3B · Unsloth UD-IQ4_XS · b13319 F16", series, 1050, 70, 96
        ),
        "heterogeneous-inference-showcase.html": html,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on stale generated files")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run without -O to enable validation")
    q, pre = load("full"), load("preliminary")
    rows = q + pre
    assert q and pre
    builds = {}
    for r in rows:
        identity = (r["build"], r["commit"])
        assert re.fullmatch("[a-f0-9]{7,40}", r["commit"])
        if r["artifact_sha256"]:
            assert builds.setdefault(r["artifact_sha256"], identity) == identity
    for asset in load("assets").values():
        assert Path(asset["name"]).name == asset["name"] and asset["size"] > 0
        for key in ("head_sha256", "content_sha256"):
            if key in asset:
                assert re.fullmatch("[a-f0-9]{64}", asset[key])
    assert len({r["config_id"][:8] for r in rows}) == len({r["receipt_sha256"] for r in rows}) == len(rows)
    assert {v for r in rows for v in r["assets"].values()} == set(load("assets"))
    for full, group in [(True, q), (False, pre)]:
        for r in group:
            verify(r, full)
    for screen in load("screens"):
        assert screen["stage"] in {"screen", "correctness-preflight"}
        assert re.fullmatch("[0-9a-f]{64}", screen["receipt_sha256"])
        assert not screen["stage_passed"] or min(screen["min_free_ready"].values()) >= 512
    controls = load("controls")
    receipts = {r["receipt_sha256"]: r for r in q}
    for c in controls:
        if c["kind"] == "screen":
            assert not c["passed"] and min(c["ready_mib"].values()) < 512 and not c["pairs"]
            continue
        r = receipts[c["receipt_sha256"]]
        assert c["passed"] and all(c[k] == r[k] for k in ("kv", "units", "context", "spec", "model"))
        for a, b in zip(c["pairs"], r["points"], strict=True):
            assert a["before_probe"] == b["occupied"] and all(
                a[k] == b[k] for k in ("local_pp", "tg", "generation_ms", "prompt_ms")
            )
    series = [("3325b4a0", "#126e83", "Vulkan", 620), ("0b7fb1fe", "#b34021", "HIP", 775)]
    outputs = {
        "results/preliminary.md": table("Qwen4 capacity probes", pre, False),
        "results/depth.svg": chart(q, "Qwen3.8 27B · Unsloth UD-IQ4_XS · b13319 F16", series, 550, 25, 128),
        "results/capacity.svg": capacity(q),
        "data/checkpoints.csv": export(q),
    }
    outputs.update(publication(q, pre))
    for family, title in FAMILIES.items():
        outputs[f"results/{family}.md"] = table(title, [r for r in q if r["family"] == family], True)
    for path, content in outputs.items():
        if args.check:
            if (ROOT / path).read_text() != content:
                raise SystemExit(f"Stale output: {path}")
        else:
            (ROOT / path).write_text(content)
    print(
        f"Verified {len(q)} full curves, {sum(len(r['points']) for r in q):,} pairs and {len(pre)} separate initial probes. Verified service and CPU Vision studies."
    )


if __name__ == "__main__":
    main()
