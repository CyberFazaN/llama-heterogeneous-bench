#!/usr/bin/env python3
"""Verify the follow-up release and rebuild its configuration index, summaries and curves."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import json
import math
from pathlib import Path

from import_v1 import read, rows, verify_checksums, write_json
from policy import CONTINUATION, LOCAL_PROBE, checkpoints, throughput
from report import ROOT, check

QWEN = "qwen4-unsloth-iq4-nl"
CYBER = "cyber-tiel-iq4-xs"
DATA = ROOT / "data/follow-up"


def read_configurations(folder, metadata):
    configs = {}
    for cohort in metadata["cohorts"]:
        with gzip.open(folder / f"b{cohort}-configurations.jsonl.gz", "rt") as stream:
            for line in stream:
                config = json.loads(line)
                key = config["id"]
                check(key not in configs and key.startswith(f"b{config['build']}-"), key)
                configs[key] = config
    return configs


def verify(folder):
    verify_checksums(folder)
    metadata = read(folder / "metadata.json")
    configs = read_configurations(folder, metadata)
    curves = defaultdict(dict)
    telemetered = set()
    for cohort in metadata["cohorts"]:
        for row in rows(folder / f"b{cohort}-checkpoints.csv"):
            key, label = row.pop("id"), row.pop("checkpoint")
            check(label not in curves[key], (key, label))
            curves[key][label] = {k: float(v) if v else None for k, v in row.items()}
        with gzip.open(folder / f"b{cohort}-telemetry.csv.gz", "rt", newline="") as stream:
            for row in csv.DictReader(stream):
                if int(row["memory_samples"]) > 0 and row["phase"].startswith("unified-local-"):
                    telemetered.add((row["id"], row["phase"].removeprefix("unified-local-")))
    check(metadata["method"] == "unified-context-v1" and configs.keys() == curves.keys(), "Coverage")
    for key, config in configs.items():
        runtime = config["runtime"]
        capacity = runtime["context"]
        reserve, expected = checkpoints(capacity)
        check(list(curves[key]) == [label for label, _ in expected] and reserve == config["reserve"],
              (key, "checkpoint policy"))
        check(config["model_id"] in metadata["models"] and str(config["build"]) in metadata["builds"]
              and config["workload_sha256"] in metadata["workloads"]
              and {"target"} <= config["artifacts"].keys()
              and all(h in metadata["assets"] for h in config["artifacts"].values()), (key, "provenance"))
        res = config["resources"]
        check(res["teardown_verified"] and res["safety_samples"] > 0
              and res["process_swap_kib"] == res["active_radeon_gap_mib"] == 0, (key, "guards"))
        check(res["min_available_ram_kib"] >= (res["active_ram_floor_gib"] or 0) * 1024**2
              and all(res["min_free_mib"][role] >= res["floor_mib"][role] >= 300
                      for role in runtime["devices"]), (key, "resource floors"))
        if res["policy"] == "legacy-total-bound":
            check(0 < res["cgroup_peak_bytes"] <= res["cgroup_stop_bytes"] < res["cgroup_hard_bytes"]
                  and res["host_total_upper_mib"] <= 24 * 1024, (key, "legacy total bound"))
        else:
            check(res["policy"] == "legacy-sampled-floor" and "host_total_upper_mib" not in res,
                  (key, "host policy"))
        check(config["controls"]["reset"] and config["controls"]["contrastive_images"] == bool(runtime["vision"]),
              (key, "feature controls"))
        origin = config.get("image_seed_positions", 0)
        if capacity > 262144:
            stream = config["extended_token_stream"]
            check(stream["origin"] == origin and stream["corpus_positions"] > 0
                  and stream["text_positions"] == max(stream["corpus_positions"], expected[-1][1] + LOCAL_PROBE - origin),
                  (key, "extended stream"))
        previous = origin
        for label, depth in expected:
            p = curves[key][label]
            check(p["allocated"] == capacity and p["occupied"] == depth
                  and p["after_probe"] == depth + LOCAL_PROBE
                  and p["generation_end"] == depth + LOCAL_PROBE + CONTINUATION <= capacity
                  and p["newly_processed"] == LOCAL_PROBE and p["generated"] == CONTINUATION, (key, label, "positions"))
            for rate, count, duration in (("local_pp", LOCAL_PROBE, "prompt_ms"),
                                          ("tg", CONTINUATION, "generation_ms"),
                                          ("native_display_tg", CONTINUATION - 1, "generation_ms"),
                                          ("cumulative_pp", depth - origin, "cumulative_ms")):
                check(math.isclose(p[rate], throughput(count, p[duration])), (key, label, rate))
            check(p["cumulative_positions"] == depth - origin and (key, label) in telemetered, (key, label, "coverage"))
            if label != "initial":
                check(p["interval_positions"] == depth - previous
                      and math.isclose(p["interval_pp"], throughput(depth - previous, p["interval_ms"])),
                      (key, label, "interval"))
            offered, accepted = p["draft_proposed"], p["draft_accepted"]
            check((offered is None and accepted is None) if runtime["spec"] == "off"
                  else offered is not None and accepted is not None and 0 <= accepted <= offered,
                  (key, label, "drafts"))
            previous = depth
        if runtime["spec"] != "off":
            check(any(p["draft_accepted"] for p in curves[key].values()), (key, "accepted drafts"))
    return metadata, configs, curves


def write_results(folder, metadata, configs, curves):
    index = ["# Follow-up configuration index", "",
             "Use the full ID in the replay tool. The compressed configuration records contain effective server arguments and asset hashes.",
             "", "| Model · weights | Build | Full curves | Paired checkpoints | Configurations |",
             "| --- | --- | ---: | ---: | --- |"]
    summary = {}
    cohorts = sorted({(c["build"], c["model_id"]) for c in configs.values()})
    for build, model in cohorts:
        profiles = [c for c in configs.values() if (c["build"], c["model_id"]) == (build, model)]
        points = sum(len(curves[c["id"]]) for c in profiles)
        label = f"{metadata['models'][model]['name']} · {metadata['models'][model]['quant']}"
        name = f"b{build}-{model}"
        summary[name] = dict(curves=len(profiles), paired_checkpoints=points,
                             host_policies=dict(Counter(c["resources"]["policy"] for c in profiles)),
                             max_allocated=max(c["runtime"]["context"] for c in profiles),
                             max_occupied=int(max(curves[c["id"]]["near"]["occupied"] for c in profiles)))
        filename = name + ".md"
        index.append(f"| {label} | b{build} | {len(profiles)} | {points} | [Browse]({filename}) |")
        lines = [f"# {label} · b{build}", "", "[Configuration index](README.md)", ""]
        for c in profiles:
            key, run, res = c["id"], c["runtime"], c["resources"]
            free = res["min_free_mib"]
            expert_layers = ", ".join(map(str, run.get("cpu_expert_layers", []))) or "none"
            lines += [f"### {key}", "",
                      f"{run['context'] // 1024}K allocated · {run['kv'].upper()}/{run['kv_v'].upper()} KV · "
                      f"CUDA:Radeon {run['split'].replace(',', ':')} · speculation {run['spec'].upper()} · "
                      f"projector {run['vision'] or 'off'} · CPU routed layers {expert_layers}", "",
                      f"Minimum free VRAM **{free['cuda']:.1f} / {free['amd']:.1f} MiB** "
                      f"(CUDA / Radeon). Host policy `{res['policy']}`, minimum system MemAvailable "
                      f"**{res['min_available_ram_kib'] / 1024**2:.2f} GiB**.", "",
                      "| Checkpoint | Occupied | Local PP | TG | Drafts accepted / offered |",
                      "| --- | ---: | ---: | ---: | ---: |"]
            for point, p in curves[key].items():
                drafts = "—" if p["draft_proposed"] is None else f"{p['draft_accepted']:.0f} / {p['draft_proposed']:.0f}"
                lines.append(f"| {point.replace('_', ' ').title()} | {p['occupied']:,.0f} | {p['local_pp']:.2f} | "
                             f"{p['tg']:.2f} | {drafts} |")
            lines.append("")
        (folder / filename).write_text("\n".join(lines))
    (folder / "README.md").write_text("\n".join(index) + "\n")
    write_json(folder / "summary.json", summary)


def render(curves):
    from figures import plt

    plt.rcParams.update({"svg.hashsalt": "historical-follow-up-v1", "svg.fonttype": "none",
                         "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
    studies = [
        ("Qwen4-35B-A3B · UD-IQ4_NL", f"b13013-{QWEN}-", [
            ("5b25d9f53d9d", "128K · GPU routed experts", "#0072B2", "o", "-"),
            ("b506cb05b1ff-2bfe29a0", "256K · 6 CPU groups", "#008264", "s", "-"),
            ("9c73b4793c5d", "448K · 14 CPU groups", "#B24B08", "^", "-"),
            ("308c03a64049", "512K · 17 CPU groups", "#593696", "D", "--"),
        ]),
        ("Cyber Tiel Coder 35B-A3B · UD-IQ4_XS", f"b13058-{CYBER}-", [
            ("d747b0a2830c", "Q8_0 · text", "#0072B2", "o", "-"),
            ("986cc1d94202", "Q8_0 · text + MTP", "#B24B08", "^", "-"),
            ("7ba4ba7e8f39", "F16 · text, different cut", "#008264", "s", "--"),
        ]),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(10.2, 7.6), layout="constrained")
    for ((title, prefix, selected), pair) in zip(studies, axes):
        for ax, metric, ylabel in zip(pair, ("local_pp", "tg"), ("Local PP (tok/s)", "TG (tok/s)")):
            for suffix, label, color, marker, style in selected:
                points = list(curves[prefix + suffix].values())
                ax.plot([p["occupied"] / 1024 for p in points], [p[metric] for p in points],
                        label=label, color=color, marker=marker, linestyle=style)
            ax.set_xlabel("Occupied positions (×1,024)")
            ax.set_ylabel(ylabel)
            ax.set_axisbelow(True)
            ax.grid(alpha=.22)
        pair[0].set_title(title + f" · {prefix.split('-')[0]}", loc="left")
        pair[1].legend(frameon=False, fontsize=9)
    path = ROOT / "figures/follow-up-curves.svg"
    fig.savefig(path, metadata={"Date": None, "Title": "Historical follow-up curves"})
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    metadata, configs, curves = verify(DATA)
    total = sum(map(len, curves.values()))
    print(f"Verified {len(configs)} complete follow-up curves and {total} PP/TG pairs.")
    if not args.check_only:
        folder = DATA / "results"
        folder.mkdir(exist_ok=True)
        write_results(folder, metadata, configs, curves)
        render(curves)


if __name__ == "__main__":
    main()
