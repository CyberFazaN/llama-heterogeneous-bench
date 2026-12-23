"""Offline publication checks. No shell command is executed."""

import copy
import json
import re
import shlex
import unittest
from xml.etree import ElementTree

import studies
from layout import command
from report import ROOT, load, verify


class Publication(unittest.TestCase):
    def test_commands(self):
        assets = load("assets")
        for r in load("full"):
            with self.subTest(id=r["config_id"]):
                args = shlex.split(command(r, assets, None, None))

                def value(flag, command_args=args):
                    return command_args[command_args.index(flag) + 1]

                device = r["devices"]
                self.assertEqual(value("-dev"), device["rtx4060"] + "," + device["rx6900xt"])
                self.assertEqual("GGML_VK_DISABLE_HOST_VISIBLE_VIDMEM=1" in args, r["backend"] == "Vulkan")
                self.assertEqual([value("-ctk"), value("-ctv")], r["kv"])
                self.assertEqual(int(value("-c")), r["context"])
                self.assertEqual(value("-m").split("/")[-1], assets[r["assets"]["target"]]["name"])
                a, b = r["units"]
                self.assertEqual(value("-ts"), f"{2 * a - 1},{2 * b + 1}")
                overrides = value("--override-tensor") if "--override-tensor" in args else ""
                self.assertEqual("=" + device["rx6900xt"] in overrides, r["pin_output"])
                self.assertEqual("=CPU" in overrides, bool(r["cpu_experts"]))
                if r["cpu_experts"]:
                    pattern = re.compile(overrides.split("=CPU")[0])
                    for operation in ("up", "gate", "down"):
                        self.assertEqual(
                            [
                                i
                                for i in range(a + b)
                                if pattern.fullmatch(f"blk.{i}.ffn_{operation}_exps.weight")
                            ],
                            r["cpu_experts"],
                        )
                if r["vision"]:
                    self.assertEqual(value("--mmproj-device"), device[r["vision"]["device"]])
                else:
                    self.assertIn("--no-mmproj", args)
                spec = r["spec"]
                self.assertEqual(value("--spec-type"), spec["type"] if spec else "none")
                if spec:
                    self.assertEqual([value("-ctkd"), value("-ctvd")], spec["kv"])
                    if "device" in spec:
                        self.assertEqual(value("-devd"), device[spec["device"]])
                wrong = "Vulkan0" if r["backend"] == "HIP" else "ROCm0"
                with self.assertRaises(ValueError):
                    command(r, assets, None, wrong)

    def test_invalid_records(self):
        row = load("full")[0]
        for field, bad in [("kv", ["invalid", "f16"]), ("units", [0, 0]), ("peak_mandatory_mib", 17000)]:
            with self.assertRaises(AssertionError):
                verify(row | {field: bad}, True)
        changed = copy.deepcopy(row)
        changed["points"][0]["tg"] += 1
        with self.assertRaises(AssertionError):
            verify(changed, True)
        with self.assertRaises(AssertionError):
            verify(load("preliminary")[0], True)

    def test_evidence(self):
        rows = load("full")
        method = (ROOT / "METHOD.md").read_text()
        for kind in {r["evidence"] for r in rows}:
            self.assertIn(f"| {kind.title()} | {sum(r['evidence'] == kind for r in rows)} |", method)
        self.assertIn(f"{sum(r['capacity_eligible'] for r in rows)} eligible rows", method)
        for row in rows:
            if row["role"] == "control":
                with self.assertRaises(AssertionError):
                    verify(row | {"capacity_eligible": True}, True)
        findings = (ROOT / "FINDINGS.md").read_text()
        for family in {r["family"] for r in rows}:
            group = [r for r in rows if r["family"] == family]
            counts = [
                sum(r["build"] == build and r["backend"] == backend for r in group)
                for build, backend in [(13115, "Vulkan"), (13319, "Vulkan"), (13319, "HIP")]
            ]
            maxima = [
                max(
                    (
                        r["context"]
                        for r in group
                        if r["capacity_eligible"] and bool(r["cpu_experts"]) == cpu
                    ),
                    default=0,
                )
                for cpu in (False, True)
            ]
            cells = " | ".join(f"{n:,}" if n else "—" for n in counts + maxima)
            self.assertIn(f"(results/{family}.md) | {cells} |", findings)

    def test_service(self):
        index = {r["config_id"][:8]: dict(r, full=True) for r in load("full")}
        service = load("service")
        studies.verify_service(service, index, set())
        cases = service["parallel"]
        pairs = studies.cohorts(cases)
        self.assertEqual(len(pairs), 30)
        self.assertFalse(any(cases[k]["pilot"] for k in pairs))
        group = pairs["q38-hip-unified-4-four-equal"]["parallel"]
        self.assertEqual(group["output"], 288)
        self.assertAlmostEqual(group["aggregate_tps"], 288 / group["wall_s"])
        self.assertAlmostEqual(group["median_native_tps"], 16.175188, places=5)
        for key, field, invalid in [
            ("q4-vk-fixed-3-rounding", "pool", 169984),
            ("q38-hip-fixed-2", "ceiling", 242688),
            ("q38-hip-unified-ram-3-cap", "cache_peak", 9),
            ("q4-hip-mtp-unified-ram-4", "min_free_work", [0, 0]),
            ("q38-hip-unified-4", "capacity_eligible", True),
        ]:
            with self.subTest(field=field), self.assertRaises(AssertionError):
                bad = copy.deepcopy(service)
                bad["parallel"][key][field] = invalid
                studies.verify_service(bad, index, set())
        cases["q38-hip-fixed-2"]["requests"]["equal-parallel-0"]["request_sha256"] = "0" * 64
        with self.assertRaises(AssertionError):
            studies.cohorts(cases)

    def test_diagnostics(self):
        data, assets = load("vision"), load("assets")
        rates = studies.diagnostics(data, assets, set())
        arms = data["diagnostics"]
        data["diagnostics"] = dict(reversed(list(arms.items())))
        self.assertEqual(rates, studies.diagnostics(data, assets, set()))
        pairs = studies.cohorts(load("service")["parallel"])
        _, lines = studies.study_tables(pairs, rates, arms)
        self.assertIn("| HIP relative to Vulkan | 24,576 | +96.59 (+28.51%) | +0.09 (+0.44%) |", lines)
        self.assertIn("| HIP+CPU relative to HIP | 8,192 | -3.09 (-0.61%) | -0.03 (-0.14%) |", lines)
        for field, invalid in [
            ("units", [23, 43]),
            ("load", {}),
            ("schedule", "pipelined"),
            ("env", {"unexpected": "1"}),
            ("projector", None),
            ("workload_sha256", None),
        ]:
            with self.subTest(field=field), self.assertRaises(AssertionError):
                bad = copy.deepcopy(data)
                bad["diagnostics"]["HIP+CPU"][field] = invalid
                studies.diagnostics(bad, assets, set())
        arms["HIP+CPU"]["images"]["vision-blue"]["encode_ms"] = 5000
        with self.assertRaises(AssertionError):
            studies.diagnostics(data, assets, set())

    def test_explorer_studies(self):
        html = (ROOT / "heterogeneous-inference-showcase.html").read_text()
        plots = json.loads(html.split("const studies=")[1].split(";\n")[0])
        self.assertEqual(
            {k: len(v) for k, v in plots.items()},
            {"Parallel": 30, "Slot memory": 2, "Session cache": 8, "CPU Vision": 5},
        )
        for group in plots.values():
            self.assertEqual(len(group), len({x["title"] for x in group}))
            for item in group:
                self.assertEqual(len(item["panels"]), 4)
                for values in item["panels"].values():
                    self.assertEqual(len(values), len(item["labels"]))
                    self.assertGreaterEqual(min(values), 0)
        self.assertNotIn("STUDY_PLACEHOLDER", html)

    def test_links(self):
        for folder in (ROOT, ROOT / "data", ROOT / "results"):
            for doc in folder.glob("*.md"):
                for url in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                    if url.startswith("https://"):
                        continue
                    path, _, anchor = url.partition("#")
                    target = doc.parent / path if path else doc
                    self.assertTrue(target.is_file(), url)
                    if anchor and target.suffix == ".html":
                        self.assertIn(f'id="{anchor}"', target.read_text())
                    elif anchor:
                        headings = re.findall(r"^#+ (.+)$", target.read_text(), re.MULTILINE)
                        self.assertIn(
                            anchor, [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings]
                        )
        for chart in (ROOT / "results").glob("*.svg"):
            ElementTree.parse(chart)


if __name__ == "__main__":
    unittest.main()
