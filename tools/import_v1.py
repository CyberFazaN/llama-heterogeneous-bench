#!/usr/bin/env python3
"""Import the finalized v1 publication export and its verified audit tables."""

import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def write_csv(path, records):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def verify_checksums(folder):
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name


def sensors(data):
    return data.replace(b"gpu_0000:01:00.0_", b"gpu_cuda_").replace(
        b"gpu_0000:08:00.0_", b"gpu_amd_")


def arguments(receipt):
    argv = receipt["argv"].copy()
    argv[0] = "llama-server"
    for flag, role in (("-m", "TARGET"), ("-md", "DRAFT"), ("--mmproj", "PROJECTOR"),
                       ("--port", "PORT")):
        if flag in argv:
            argv[argv.index(flag) + 1] = "{" + role + "}"
    assert not any(v.startswith("/") or re.search(r"auth|api.key|password", v, re.I) for v in argv)
    # Device ordinals depend on what the local Vulkan loader enumerates.
    return [re.sub(r"CUDA[0-9]+|Vulkan[0-9]+",
                   lambda m: "{CUDA}" if m[0].startswith("CUDA") else "{RADEON}", v) for v in argv]


def import_release(source, out, history):
    base = source / "publication/v1"
    final = source / "publication/v1-remediated"
    audit = source / "analysis"
    for folder in (base, final):
        verify_checksums(folder)
    old = read(base / "metadata.json")
    metadata = read(final / "metadata.json")
    mapping = read(final / "remediations.json")
    ids = {p["profile_id"] for p in metadata["profiles"]}
    baseline = {p["profile_id"]: p for p in old["profiles"]}
    originals = {p["profile_id"] for p in read(source / "registry-inventory.json")["profiles"]}
    manifest = read(source / "runs/remediation-v1/validated/manifest.json")["profiles"]
    assert ids == set(manifest) == {mapping.get(p, {}).get("active_profile", p) for p in originals}
    assert len(ids) == 191 and len(baseline) == 184 and not metadata["gaps"]
    assert set(mapping) == {p["profile_id"] for p in old["gaps"]}
    assert sum(m["unchanged"] for m in mapping.values()) == 2
    assert set(baseline).isdisjoint(m["active_profile"] for m in mapping.values())
    for name in ("checkpoints.csv", "hardware-phases.csv"):
        prior = rows(base / name)
        assert prior == [r for r in rows(final / name) if r["profile_id"] in baseline], name
    assert len(rows(base / "checkpoints.csv")) == 872
    assert len(rows(final / "checkpoints.csv")) == 907
    assert (base / "request-timings.jsonl").read_text().splitlines() == [
        line for line in (final / "request-timings.jsonl").read_text().splitlines()
        if json.loads(line)["profile_id"] in baseline]
    for key in baseline:
        for path in (base / "telemetry" / key).iterdir():
            new = final / "telemetry" / key / path.name
            inflate = gzip.decompress if path.suffix == ".gz" else lambda data: data
            assert inflate(path.read_bytes()) == inflate(new.read_bytes()), (key, path.name)

    out.mkdir(parents=True, exist_ok=True)
    history.mkdir(parents=True, exist_ok=True)
    resources = {r["profile_id"]: r for r in rows(audit / "profiles.csv")}
    assert set(resources) == ids
    for p in metadata["profiles"]:
        key = p["profile_id"]
        if key in baseline:
            assert p == baseline[key]
        r = resources[key]
        receipt = read(source / r["path"])
        assert receipt["passed"] and receipt["exit"] == 0 and not receipt["guard"]
        assert receipt["profile_id"] == key and receipt["configuration_sha256"] == p["configuration_sha256"]
        assert receipt["tooling_id"] == p["tooling_id"]
        assert all(receipt["profile"][k] == v for k, v in p["runtime"].items())
        p["argv"] = arguments(receipt)
        p["environment_overrides"] = dict(LC_ALL="C", CUDA_DEVICE_ORDER="PCI_BUS_ID")
        for field, var in (("graphics_queue", "GGML_VK_ALLOW_GRAPHICS_QUEUE"),
                           ("sync_vulkan", "GGML_VK_DISABLE_ASYNC"),
                           ("device_local_vulkan", "GGML_VK_DISABLE_HOST_VISIBLE_VIDMEM")):
            if receipt["profile"].get(field):
                p["environment_overrides"][var] = "1"
        p["runtime"]["cold_profile"] = bool(receipt["profile"].get("cold_profile"))
        p["architecture"] = r["arch"]
        p["resources"] = {k: float(r[k]) if r[k] else None for k in (
            "min_ram_gib", "max_rss_gib", "floor_cuda", "floor_amd", "raw_cuda", "raw_amd", "load_swap", "memory_samples")}
        p["origin"] = "baseline" if key in baseline else "remediation"
    for env in metadata["environments"].values():
        for device in env["devices"]:
            del device["bdf"]
    metadata.pop("pilot_preview")
    write_json(out / "metadata.json", metadata)

    for name in ("checkpoints.csv", "request-timings.jsonl"):
        (out / name).write_text((final / name).read_text())
    for name in ("cache-repair.csv", "vision-seeds.csv", "phase-headroom.csv"):
        (out / name).write_text((audit / name).read_text())
    timing = rows(audit / "performance.csv")
    write_csv(out / "timing-audit.csv", [{k: row[k] for k in (
        "profile_id", "checkpoint", "native_display_tg", "generated_sha256")} for row in timing])
    for name, folder in (("hardware-phases.csv", final), ("hardware.csv.gz", audit)):
        inp = (folder / name).read_bytes()
        if name.endswith(".gz"):
            inp = gzip.decompress(inp)
        dest = out / (name if name.endswith(".gz") else name + ".gz")
        dest.write_bytes(gzip.compress(sensors(inp), compresslevel=9, mtime=0))
    with (out / "telemetry.tar.gz").open("wb") as stream, gzip.GzipFile(
            filename="", fileobj=stream, mode="wb", mtime=0) as zipped:
        with tarfile.open(fileobj=zipped, mode="w") as archive:
            for path in sorted((final / "telemetry").glob("*/*")):
                data = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
                name = str(path.relative_to(final / "telemetry")).removesuffix(".gz")
                info = tarfile.TarInfo(name)
                data = sensors(data)
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))

    trials = read(final / "remediation-trials.json")
    selected = {t["profile_id"]: t for t in trials if t["selected"]}
    assert set(selected) == {m["active_profile"] for m in mapping.values()}
    old_rows = {}
    deltas = rows(audit / "remediation.csv")
    for row in deltas:
        key = row["a"]
        if key not in old_rows:
            receipt = read(source / row["original_path"])
            assert receipt["guard"] and not receipt["out_of_memory"]
            old_rows[key] = dict(argv=arguments(receipt), minimum_free_mib=receipt["minimum_free_mib"],
                                 checkpoints={name: point["pair"] for name, point in receipt["checkpoints"].items()
                                              if "pair" in point})
        del row["original_path"], row["final_path"]
    write_csv(history / "shared-depth-deltas.csv", deltas)
    write_json(history / "original-partial.json", old_rows)
    write_json(history / "mapping.json", mapping)
    # Allowlist fields from reduced-scope trials as well as accepted full runs.
    fields = ("original_profile_id", "profile_id", "method", "selected", "passed", "exit", "resource_guard",
              "tooling_id", "updates", "minimum_free_mib", "floors", "active_swap_kib", "active_radeon_gap_mib",
              "paired_checkpoints", "initial_pp", "initial_tg")
    write_json(history / "trials.json", [{k: t[k] for k in fields if k in t} for t in trials])

    inputs = sorted(path for path in out.iterdir() if path.is_file() and path.name not in {"README.md", "SHA256SUMS"})
    (out / "SHA256SUMS").write_text("".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in inputs
    ))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, help="directory containing the authorized v1 exports, manifests and audit")
    cli.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    options = cli.parse_args()
    import_release(options.source, options.root / "data/v1", options.root / "legacy/remediation")
