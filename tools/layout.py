"""Print a recorded placement command for inspection. Never starts a server."""

import argparse
import shlex
import re

from report import load


def command(r, assets, cuda, radeon):
    cuda = cuda or r["devices"]["rtx4060"]
    radeon = radeon or r["devices"]["rx6900xt"]
    prefix = {"HIP": "ROCm", "Vulkan": "Vulkan"}[r["backend"]]
    if not re.fullmatch("CUDA[0-9]+", cuda) or not re.fullmatch(prefix + "[0-9]+", radeon):
        raise ValueError("Device override must preserve the recorded backend")
    devices = {"rtx4060": cuda, "rx6900xt": radeon}

    def file(role):
        key = r["assets"][role]
        return f"models/{r['model']}/{assets[key]['name']}"

    a, b = r["units"]
    k, v = r["kv"]
    cmd = [
        "env",
        "CUDA_DEVICE_ORDER=PCI_BUS_ID",
        *(f"{k}={v}" for k, v in r["env"].items()),
        "llama-server",
        "--offline",
        "-m",
        file("target"),
        "--host",
        "127.0.0.1",
        "-c",
        r["context"],
        "-np",
        1,
        "-t",
        r["threads"],
        "-b",
        r["batch"],
        "-ub",
        r["ubatch"],
        "-fa",
        "on",
        "-ctk",
        k,
        "-ctv",
        v,
        "-ngl",
        "all",
        "--fit",
        "off",
        "--cache-ram",
        0,
        "--no-context-shift",
        "-lv",
        4,
        "-dev",
        f"{cuda},{radeon}",
        "-sm",
        "layer",
        "--jinja",
        "-ts",
        f"{2 * a - 1},{2 * b + 1}",
        "--load-mode",
        r["load"]["mode"],
    ]
    if r["threads_batch"]:
        cmd += ["-tb", r["threads_batch"]]
    if r["load"].get("lazy"):
        cmd += ["--lazy-mode", "on"]
    overrides = []
    if r["cpu_experts"]:
        ids = "|".join(map(str, r["cpu_experts"]))
        overrides.append(rf"^blk\.({ids})\.ffn_(up|down|gate_up|gate)_(ch)?exps\.weight$=CPU")
    if r["pin_output"]:
        overrides.append(rf"^output\.weight$={radeon}")
    if overrides:
        cmd += ["--override-tensor", ",".join(overrides)]
    if r["vision"]:
        cmd += ["--mmproj", file("projector"), "--mmproj-device", devices[r["vision"]["device"]]]
    else:
        cmd += ["--no-mmproj"]
    s = r["spec"]
    if s:
        cmd += [
            "--spec-type",
            s["type"],
            "--spec-draft-n-max",
            s["n_max"],
            "-ctkd",
            s["kv"][0],
            "-ctvd",
            s["kv"][1],
        ]
        if "device" in s:
            cmd += ["-md", file("drafter"), "-devd", devices[s["device"]], "-ngld", "all"]
    else:
        cmd += ["--spec-type", "none"]
    return shlex.join(map(str, cmd))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", help="unique full measurement ID prefix")
    parser.add_argument("--cuda")
    parser.add_argument("--radeon")
    args = parser.parse_args()
    matches = [r for r in load("full") if r["config_id"].startswith(args.id)]
    if len(matches) != 1:
        parser.error("expected one matching full measurement")
    row = matches[0]
    try:
        line = command(row, load("assets"), args.cuda, args.radeon)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"# llama.cpp b{row['build']} ({row['commit']}) CUDA + {row['backend']}")
    print(f"# Evidence: {row['evidence']} · capacity selection: {row['capacity_eligible']}")
    if row.get("evidence_note"):
        print("# " + row["evidence_note"])
    assets = load("assets")
    for role, key in row["assets"].items():
        asset = assets[key]
        digest = "content_sha256" if "content_sha256" in asset else "head_sha256"
        print(f"# {role}: {asset['name']} ({asset['size']} bytes) {digest}={asset[digest]}")
    print(line)
