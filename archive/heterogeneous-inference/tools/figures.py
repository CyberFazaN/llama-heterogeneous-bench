"""Generate figures from verified v1 checkpoints and controlled comparisons."""
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

COLORS = ("#0072B2", "#B24B08", "#008264")


def render(folder, curves, comparisons, configurations, models):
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

    figures, axes = plt.subplots(1, 2, figsize=(8.6, 4.3), sharex=True, layout="constrained")
    picks = (
        ("qwen-unsloth-363d268fba1e", "Qwen3.8-27B · Unsloth", "o"),
        ("inkling-unsloth-65e5fe0c28c7", "Inkling 2 Mini · Unsloth", "s"),
        ("cyber-tiel-q4-k-xl-578b6d7ed9e2", "Cyber Tiel Coder 35B-A3B · peculiar-ragdoll", "^"),
    )
    for (key, name, marker), color in zip(picks, COLORS):
        configuration = configurations[key]
        quant = models[configuration["model_id"]]["quant"].removesuffix(" (mixed)")
        points = list(curves[key].values())
        depth = [p["occupied"] / 1024 for p in points]
        for ax, metric in zip(axes, ("local_pp", "tg")):
            ax.plot(depth, [p[metric] for p in points], marker=marker, color=color,
                    label=f"{name} · {quant}", markersize=5)
    for ax in axes:
        ax.set_xlabel("Occupied positions (×1,024)")
        ax.set_ylabel("Tokens per second")
        ax.set_xticks([8, 16, 32, 48])
        ax.set_ylim(bottom=0)
    axes[0].set_title("Local prompt processing")
    axes[1].set_title("Token generation")
    figures.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center",
                   frameon=False, fontsize=10)
    figures.suptitle("Text inference as context fills\n64K allocated · F16 KV · speculation off · GPU-resident",
                     fontsize=13, fontweight="bold")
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
            ("Qwen3.8-27B · MTP", "qwen-", "mtp"),
            ("Cyber Tiel Coder 35B-A3B\nUD-IQ4_XS · MTP", "cyber-", "mtp"),
            ("Inkling 2 Mini · DSpark", "inkling-", "dspark")), (COLORS[0], COLORS[2], COLORS[1])):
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
            ("GPU-resident target weights · all families", "#536478", lambda p: not p["runtime"].get("cpu_expert_layers")),
            ("CPU expert offload · Cyber Tiel Coder 35B-A3B", COLORS[2], lambda p: bool(p["runtime"].get("cpu_expert_layers")))):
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
