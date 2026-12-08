#!/usr/bin/env python3
"""Verify the public v1 dataset and regenerate tables and figures."""
import argparse
from collections import Counter
import itertools
import json
import math
from pathlib import Path
from statistics import median

from import_v1 import read, rows, write_csv, write_json
from policy import checkpoints, summarize_build, validate_pair

ROOT = Path(__file__).resolve().parents[1]
LABELS = ("initial", "quarter", "mid", "three_quarters", "near")


def effective_runtime(runtime):
    effective = dict(runtime)
    effective["kv_v"] = effective.get("kv_v", effective["kv"])
    if effective["spec"] != "off":
        effective["draft_kv_v"] = effective.get("draft_kv_v", effective["draft_kv"])
    for flag in ("graphics_queue", "device_local_vulkan", "serial_layers", "sync_vulkan",
                 "cold_profile", "no_op_offload"):
        effective[flag] = bool(effective.get(flag))
    return effective


def comparison(a, b, models):
    ra, rb = (effective_runtime(p["runtime"]) for p in (a, b))
    keys = ra.keys() | rb.keys()
    differences = {k for k in keys if ra.get(k) != rb.get(k)}
    target = differences - {"vram_floor_mib", "min_ram_gib", "host_expert_mib"}
    draft = {k for k in target if k.startswith("draft_")}
    target -= draft
    if a["model_id"] == b["model_id"]:
        if target == {"context"} and not draft:
            return "capacity", differences
        if target == {"spec"} and ra["spec"] == "off":
            return rb["spec"], differences
        if target == {"vision"} and not draft and not ra["vision"] and rb["vision"]:
            return "vision", differences
        if target and target <= {"kv", "kv_v"} and draft <= {"draft_kv", "draft_kv_v"}:
            return "kv", differences
    elif models[a["model_id"]]["name"] == models[b["model_id"]]["name"] and not (target or draft):
        return "quant", differences
    return None, differences


def change(value, baseline):
    return 100 * (value / baseline - 1)


def check(enabled, label):
    if not enabled:
        raise ValueError(label)


def verify(folder):
    meta = read(folder / "metadata.json")
    configurations = {p["profile_id"]: p for p in meta["profiles"]}
    timings = {}
    for line in (folder / "request-timings.jsonl").read_text().splitlines():
        record = json.loads(line)
        check(record["profile_id"] not in timings, "Duplicate timing record")
        timings[record["profile_id"]] = record
    native = {(r["profile_id"], r["checkpoint"]): r for r in rows(folder / "timing-audit.csv")}
    curves = {key: {} for key in configurations}
    points = rows(folder / "checkpoints.csv")
    check(meta["method"] == "unified-context-v1" and meta["schema_version"] == 1, "Method or schema")
    check(len(points) == len(native) == 907 and len(timings) == len(configurations) == len(meta["profiles"]) == 191
          and not meta["gaps"] and timings.keys() == configurations.keys(), "Coverage")
    for row in points:
        key, label = row["profile_id"], row["checkpoint"]
        check(label not in curves[key], (key, label, "duplicate"))
        point = {k: (float(v) if v else None) for k, v in row.items() if k not in ("profile_id", "checkpoint")}
        point.update(profile_id=key, checkpoint=label)
        curves[key][label] = point
    for key, p in configurations.items():
        runtime = p["runtime"]
        capacity = runtime["context"]
        reserve, expected = checkpoints(capacity)
        check(p["reserve"] == reserve and list(curves[key]) == [label for label, _ in expected], (key, "checkpoint policy"))
        check(capacity <= meta["models"][p["model_id"]]["native_context"], (key, "native context"))
        check(not p["active_swap_kib"] and not p["active_radeon_gap_mib"], (key, "residency or swap"))
        for role, free in p["minimum_free_mib"].items():
            check(free >= p["resources"]["floor_" + role] >= 300, (key, role, "floor"))
        trace = timings[key]
        previous = origin = (p["multimodal_seed"] or {}).get("positions", 0)
        for label, depth in expected:
            row = curves[key][label]
            req = trace["requests"]["unified-local-" + label]
            pair = validate_pair(req, depth, capacity, speculative=runtime["spec"] != "off")
            check(row["occupied"] == depth and row["allocated"] == capacity
                  and row["occupancy_percent"] == 100 * depth / capacity, (key, label, "depth"))
            for field, measured in (("after_probe", "after_probe"), ("generation_end", "generation_end"),
                                    ("local_pp", "local_pp"), ("tg", "tg"), ("local_new", "newly_processed"),
                                    ("reused", "before_probe"), ("generated", "generated"),
                                    ("prompt_ms", "prompt_ms"), ("generation_ms", "generation_ms")):
                check(row[field] == pair[measured], (key, label, field))
            for field, measured in (("draft_proposed", "proposed"), ("draft_accepted", "accepted"),
                                    ("acceptance", "fraction")):
                check(row[field] == (pair["drafts"] or {}).get(measured), (key, label, field))
            spans = [op for op in trace["build_operations"] if op["end"] <= depth]
            for prefix, start, ops in (("cumulative", origin, spans),
                                        ("interval", previous, [op for op in spans if op["start"] >= previous])):
                if prefix == "interval" and label == "initial":
                    check(all(row["interval_" + suffix] is None for suffix in ("start", "new", "ms", "pp")),
                          (key, "unexpected Initial interval"))
                    continue
                totals = summarize_build(ops, start, depth)
                for suffix, measured in (("origin" if prefix == "cumulative" else "start", "start"),
                                         ("new", "newly_processed"), ("ms", "prompt_ms"), ("pp", "pp")):
                    check(row[prefix + "_" + suffix] == totals[measured], (key, label, prefix, suffix))
            check(row["cold_pp"] == (row["cumulative_pp"] if label == "initial" and origin == 0 else None),
                  (key, label, "cold PP"))
            check(math.isclose(float(native[key, label]["native_display_tg"]), 255000 / row["generation_ms"]),
                  (key, label, "native TG"))
            previous = depth
    return meta, configurations, curves, native


def matched_rows(configs, curves, models, native):
    ordered = sorted(configs.values(), key=lambda p: (
        p["runtime"]["context"], p["runtime"]["spec"] != "off", bool(p["runtime"]["vision"]),
        -models[p["model_id"]]["target"]["size_bytes"], p["profile_id"]))
    for a, b in itertools.combinations(ordered, 2):
        method, differences = comparison(a, b, models)
        if not method:
            continue
        ka, kb = a["profile_id"], b["profile_id"]
        rhs = {r["occupied"]: r for r in curves[kb].values()}
        for p in curves[ka].values():
            q = rhs.get(p["occupied"])
            if q is None:
                continue
            la, lb = p["checkpoint"], q["checkpoint"]
            yield dict(kind=method, a=ka, b=kb, changed=" ".join(sorted(differences)),
                       occupied=int(p["occupied"]), point_a=la, point_b=lb,
                       acceptance_a=p["acceptance"], acceptance_b=q["acceptance"],
                       same_generated_ids=native[ka, la]["generated_sha256"] == native[kb, lb]["generated_sha256"],
                       local_pp_pct=change(q["local_pp"], p["local_pp"]), tg_pct=change(q["tg"], p["tg"]),
                       tg_delta=q["tg"] - p["tg"],
                       min_cuda_delta=b["resources"]["raw_cuda"] - a["resources"]["raw_cuda"],
                       min_amd_delta=b["resources"]["raw_amd"] - a["resources"]["raw_amd"])


def results(out, metadata, configs, curves):
    index = ["# Configuration index", "",
             "Every row links to one model-artifact table. Rates and exact Near occupancy are listed in each table.",
             "", "| Artifact | Quantization | Configurations | Allocations (Ki positions) |",
             "| --- | --- | ---: | --- |"]
    for model, asset in metadata["models"].items():
        group = [p for p in configs.values() if p["model_id"] == model]
        capacities = ", ".join(str(c // 1024) for c in sorted({p["runtime"]["context"] for p in group}))
        index.append(f"| [{asset['name']}]({model}.md) | {asset['quant']} | {len(group)} | {capacities} |")
        page = [f"# {asset['name']} · {asset['quant']}", "",
                f"Target file `{asset['target']['file']}` ({asset['target']['size_bytes']:,} bytes).",
                "", f"To find the effective arguments or replay a row, prepend `{model}-` to its ID suffix.",
                "", "[Configuration index](README.md) · [Runtime metadata](../metadata.json) · "
                "[Artifacts and replay instructions](../../../docs/reproduce.md)", "",
                "Each PP/TG cell reports tok/s. Initial is 8,192 occupied positions. Mid is half the allocation.",
                "GPU split is in device order CUDA:Radeon. Radeon-only trials show `Radeon`. CPU blocks identify explicit routed-expert placement.",
                "", "| ID suffix | Allocated K | K/V | Spec. | Projector | Split | CPU blocks | Initial PP/TG | Mid PP/TG | Near occupied | Near PP/TG |",
                "| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |"]
        for p in sorted(group, key=lambda p: (p["runtime"]["context"], p["runtime"]["spec"], p["profile_id"])):
            key, r = p["profile_id"], p["runtime"]
            point = curves[key]
            def rate(label):
                v = point[label]
                return f"{v['local_pp']:.1f} / {v['tg']:.1f}"
            split = r["split"].replace(",", ":") if r["split"] else "Radeon"
            cpu = ", ".join(map(str, r.get("cpu_expert_layers", []))) or "—"
            page.append(f'| <a name="{key}"></a>`{key.removeprefix(model + "-")}` |'
                        f" {r['context']//1024} | "
                        f"{r['kv']}/{r.get('kv_v', r['kv'])} | {r['spec']} | {r['vision'] or '—'} | "
                        f"{split} | {cpu} | {rate('initial')} | {rate('mid')} | "
                        f"{int(point['near']['occupied']):,} | {rate('near')} |")
        (out / f"{model}.md").write_text("\n".join(page) + "\n")
    (out / "README.md").write_text("\n".join(index) + "\n")


def summarize(configs, curves, pairs):
    near = [c["near"] for c in curves.values()]
    changes = {metric: median(change(c["near"][metric], c["initial"][metric]) for c in curves.values())
               for metric in ("local_pp", "tg", "cumulative_pp")}
    capacity = [r for r in pairs if r["kind"] == "capacity" and r["occupied"] == 8192]
    spec = {}
    for name, prefix, mode in (("Dense Qwen MTP", "qwen-", "mtp"), ("Cyber Tiel IQ4_XS MTP", "cyber-", "mtp"),
                               ("Inkling DSpark", "inkling-", "dspark")):
        subset = [r for r in pairs if r["kind"] == mode and r["a"].startswith(prefix)]
        spec[name] = {point: {"n": len(at_point),
                             "tg_pct": median(r["tg_pct"] for r in at_point),
                             "local_pp_pct": median(r["local_pp_pct"] for r in at_point)}
                      for point in LABELS if (at_point := [r for r in subset if r["point_a"] == point])}
    return dict(curves=len(curves), pairs=sum(map(len, curves.values())), models=len({p["model_id"] for p in configs.values()}),
                by_capacity=dict(sorted(Counter(int(r["allocated"]) for r in near).items())),
                near_median_change_pct=changes,
                near_tg_increased=[k for k, c in curves.items() if c["near"]["tg"] > c["initial"]["tg"]],
                adjacent_increases={metric: sum(q[metric] > p[metric] for c in curves.values()
                                                 for p, q in itertools.pairwise(c.values()))
                                    for metric in ("local_pp", "tg")},
                capacity_at_initial=dict(n=len(capacity), **{field: median(row[field] for row in capacity)
                                      for field in ("local_pp_pct", "tg_pct", "min_cuda_delta", "min_amd_delta")}),
                speculation=spec)


def checkpoint_statistics(curves):
    """Report populations and medians for the figures and depth analysis."""
    for label in LABELS:
        points = [c[label] for c in curves.values() if label in c]
        for metric in ("local_pp", "interval_pp", "cumulative_pp", "cold_pp", "tg"):
            values = [p[metric] for p in points if p[metric] is not None]
            if values:
                yield dict(checkpoint=label, metric=metric, n=len(values),
                           median=median(values), minimum=min(values), maximum=max(values))


def crossovers(pairs):
    groups = {}
    for pair in pairs:
        if pair["kind"] in {"mtp", "dspark"}:
            groups.setdefault((pair["kind"], pair["a"], pair["b"]), []).append(pair)
    for (mode, a, b), points in groups.items():
        reversals = [f"{p['occupied']}–{q['occupied']}" for p, q in itertools.pairwise(points)
                     if p["tg_pct"] * q["tg_pct"] < 0]
        yield dict(mode=mode, a=a, b=b, n=len(points), tg_reversal_intervals=";".join(reversals),
                   initial_tg_pct=points[0]["tg_pct"], near_tg_pct=points[-1]["tg_pct"],
                   initial_acceptance=points[0]["acceptance_b"], near_acceptance=points[-1]["acceptance_b"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign", type=Path, default=ROOT / "data/v1")
    parser.add_argument("--figures", type=Path, default=ROOT / "figures")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    meta, configs, curves, native = verify(args.campaign)
    pairs = list(matched_rows(configs, curves, meta["models"], native))
    summary = summarize(configs, curves, pairs)
    history = ROOT / "legacy/remediation"
    mapping = read(history / "mapping.json")
    selected = {t["profile_id"]: t for t in read(history / "trials.json") if t["selected"]}
    check(len(mapping) == len(selected) == 7 and set(selected) == {m["active_profile"] for m in mapping.values()}
          == {k for k, p in configs.items() if p["origin"] == "remediation"}, "Remediation coverage")
    for key, trial in selected.items():
        check(trial["passed"] and trial["minimum_free_mib"] == configs[key]["minimum_free_mib"]
              and trial["tooling_id"] == configs[key]["tooling_id"]
              and all(configs[key]["runtime"][k] == v for k, v in trial["updates"].items()), (key, "remediation"))
    if not args.check_only:
        from figures import render
        output = args.campaign / "results"
        output.mkdir(exist_ok=True)
        results(output, meta, configs, curves)
        write_csv(output / "matched-comparisons.csv", pairs)
        write_csv(output / "checkpoint-statistics.csv", list(checkpoint_statistics(curves)))
        write_csv(output / "speculation-curves.csv", list(crossovers(pairs)))
        write_json(output / "summary.json", summary)
        render(args.figures, curves, pairs, configs, meta["models"])
    print(f"Verified {summary['curves']} complete curves and {summary['pairs']} checkpoint pairs.")


if __name__ == "__main__":
    main()
