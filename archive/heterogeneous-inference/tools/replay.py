#!/usr/bin/env python3
"""Print a portable server command or replay one v1 workload on a local server."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import time
import urllib.request

from follow_up import read_configurations
from import_v1 import read
from policy import checkpoints
from vision_fixture import diagram
from workload import corpus, measure_curve

DATA = Path(__file__).resolve().parents[1] / "data/v1"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("configuration")
    modes = parser.add_subparsers(dest="mode", required=True)
    command = modes.add_parser("command")
    command.add_argument("--target", required=True)
    command.add_argument("--projector")
    command.add_argument("--draft")
    command.add_argument("--cuda")
    command.add_argument("--radeon")
    command.add_argument("--port", type=int, default=8080)
    replay = modes.add_parser("measure")
    replay.add_argument("--upstream", type=Path, required=True)
    replay.add_argument("--server-log", type=Path, required=True)
    replay.add_argument("--port", type=int, default=8080)
    replay.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    metadata = read(DATA / "metadata.json")
    profiles = {p["profile_id"]: p for p in metadata["profiles"]}
    p = profiles.get(args.configuration)
    workload_expected = metadata["workload"]
    if p is None:
        follow_up = DATA.with_name("follow-up")
        catalog = read(follow_up / "metadata.json")
        p = read_configurations(follow_up, catalog).get(args.configuration)
        if p is not None:
            workload_expected = catalog["workloads"][p["workload_sha256"]]
            p["architecture"] = catalog["models"][p["model_id"]]["architecture"]
    if p is None:
        parser.error("Unknown configuration ID (use the full ID from the configuration index)")
    if args.mode == "command":
        values = {key: getattr(args, key.lower()) for key in ("TARGET", "PROJECTOR", "DRAFT", "CUDA", "RADEON", "PORT")}
        argv = p["argv"]
        for key, value in values.items():
            token = "{" + key + "}"
            if any(token in word for word in argv):
                if value is None:
                    parser.error(f"--{key.lower()} is required for this configuration")
                argv = [word.replace(token, str(value)) for word in argv]
        print(shlex.join(["env", *(f"{k}={v}" for k, v in p["environment_overrides"].items()), *argv]))
        return

    if args.output.exists() or not args.server_log.is_file():
        parser.error("Use a new output file and an existing server log")
    text, workload = corpus(args.upstream)
    images = tuple(diagram(swapped=swap) for swap in (False, True))
    workload["image_fixture_sha256"] = [hashlib.sha256(image).hexdigest() for image in images]
    if workload != workload_expected:
        parser.error("The reconstructed corpus or fixtures failed verification")
    profile = p | dict(allocated=p["runtime"]["context"], spec=p["runtime"]["spec"],
                       checkpoints=dict(checkpoints(p["runtime"]["context"])[1]))
    evidence = {"requests": {}}
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def request(route, payload):
        req = urllib.request.Request(f"http://127.0.0.1:{args.port}{route}",
                                     data=json.dumps(payload).encode() if payload is not None else None,
                                     headers={"Content-Type": "application/json"})
        start = time.monotonic()
        with opener.open(req, timeout=3600) as response:
            value = json.load(response)
        return {"response": value, "wall_s": time.monotonic() - start}

    measure_curve(profile, text, workload, request, [""], evidence, 5_000_000_000,
                  args.server_log, images if p["runtime"]["vision"] else ())
    # Public replay preserves numerical evidence and avoids dumping generated text or raw log lines.
    evidence["requests"] = {
        key: {"wall_s": record["wall_s"], "timings": record["response"]["timings"],
              "cache_media_events": len(record["cache_media_events"])}
        for key, record in evidence["requests"].items()
    }
    with args.output.open("x") as stream:
        json.dump(evidence, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
