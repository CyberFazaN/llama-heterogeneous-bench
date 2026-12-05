"""Generate figures from verified v1 checkpoints and controlled comparisons."""
from collections import defaultdict
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

COLORS = ("#0072B2", "#B24B08", "#008264")


def render(folder, curves, comparisons, configurations):
    folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"svg.hashsalt": "unified-context-v1", "font.family": "DejaVu Sans",
                         "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.facecolor": "white", "axes.facecolor": "white"})

    def save(fig, name, title):
        for ax in fig.axes:
            ax.set_axisbelow(True)
            ax.grid(axis="y", alpha=.22)
        path = folder / name
        fig.savefig(path, format="svg", metadata={"Date": None, "Title": title})
        path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
        plt.close(fig)

    figures, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    picks = {
        "Cyber Tiel IQ4_XS · 256K text": "cyber-tiel-iq4-xs-eaaa7fac82e6",
        "Inkling Unsloth · 32K vision + DSpark": "inkling-unsloth-9717ee611f36",
        "Qwen RVN · 32K vision + MTP": "qwen-rvn-2c7eed7f9ee6",
    }
    for (name, key), color in zip(picks.items(), COLORS):
        points = list(curves[key].values())
        depth = [p["occupied"] / 1024 for p in points]
        for ax, metric in zip(axes, ("local_pp", "tg")):
            ax.plot(depth, [p[metric] for p in points], "o-", color=color, label=name, markersize=4)
            ax.set_xlabel("Occupied positions (×1,024)")
    axes[0].set_ylabel("Local prompt processing (tok/s)")
    axes[1].set_ylabel("Token generation (tok/s)")
    axes[0].legend(loc="upper right", fontsize=8)
    figures.suptitle("Context performance in three tested configurations", fontweight="bold")
    save(figures, "example-curves.svg", "Local prompt processing and generation versus occupied depth")

    figures, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True, layout="constrained")
    groups = defaultdict(list)
    for curve in curves.values():
        groups[int(curve["near"]["allocated"] / 1024)].append(curve)
    for ax, metric, color in zip(axes, ("local_pp", "tg"), COLORS):
        capacities = sorted(groups)
        distributions = [[curve["near"][metric] / curve["initial"][metric]
                          for curve in groups[c]] for c in capacities]
        ax.boxplot(distributions, positions=capacities, widths=15, showfliers=True,
                   medianprops={"color": color, "linewidth": 2})
        ax.axhline(1, color="#666666", linewidth=.8, linestyle="--")
        ax.set_xticks(capacities, [f"{c}\n(n={len(groups[c])})" for c in capacities], fontsize=8)
        ax.set_xlabel("Allocated capacity (×1,024 positions)")
        ax.set_title("Local PP" if metric == "local_pp" else "Token generation")
        ax.yaxis.set_major_formatter(PercentFormatter(1))
    axes[0].set_ylabel("Near throughput / Initial throughput")
    figures.suptitle("Throughput retained near capacity across 191 configurations", fontweight="bold")
    save(figures, "context-retention.svg", "Near-to-Initial throughput retention by slot capacity")

    figures, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True, layout="constrained")
    for ax, (title, prefix, mode), color in zip(axes, (
            ("Dense Qwen MTP", "qwen-", "mtp"), ("Cyber Tiel IQ4_XS MTP", "cyber-", "mtp"),
            ("Inkling DSpark", "inkling-", "dspark")), COLORS):
        groups = defaultdict(list)
        for row in comparisons:
            if row["a"].startswith(prefix) and row["kind"] == mode:
                groups[row["a"], row["b"]].append(row)
        for group in groups.values():
            ax.plot([row["occupied"]/1024 for row in group], [row["tg_pct"] for row in group],
                    ".-", alpha=.65, color=color, markersize=4)
        ax.axhline(0, color="#555555", linestyle="--", linewidth=1)
        ax.set_xlabel("Occupied positions (×1,024)")
        ax.set_title(f"{title}\n{len(groups)} matched pairs")
        ax.yaxis.set_major_formatter(PercentFormatter())
    axes[0].set_ylabel("TG change vs. speculation off")
    figures.suptitle("Speculative decoding at matched occupied depths", fontweight="bold")
    save(figures, "speculation.svg", "Change in generation rate with speculative decoding")

    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    for label, color, predicate in (
            ("GPU-resident target", COLORS[0], lambda p: not p["runtime"].get("cpu_expert_layers")),
            ("Selected CPU experts", COLORS[1], lambda p: bool(p["runtime"].get("cpu_expert_layers")))):
        values = [p for p in configurations.values() if predicate(p) and len(p["runtime"]["devices"]) == 2]
        ax.scatter([p["resources"]["raw_cuda"] for p in values], [p["resources"]["raw_amd"] for p in values],
                   label=f"{label} (n={len(values)})", color=color, alpha=.68, s=25)
    ax.axhline(512, color="#666666", linewidth=.9, linestyle="--")
    ax.axvline(512, color="#666666", linewidth=.9, linestyle="--", label="512 MiB reference")
    ax.set_xlabel("Minimum free NVIDIA VRAM (MiB)")
    ax.set_ylabel("Minimum free Radeon VRAM (MiB)")
    ax.set_title("Per-device headroom across 189 mixed-GPU configurations", fontweight="bold")
    ax.legend(loc="upper left", fontsize=9)
    save(fig, "device-headroom.svg", "Minimum free VRAM per GPU across mixed-device configurations")
