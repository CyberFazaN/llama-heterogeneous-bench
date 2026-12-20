"""Offline publication checks. No shell command is executed."""

import copy
import re
import shlex
import unittest
from xml.etree import ElementTree

from layout import command
from report import ROOT, load, verify


class Publication(unittest.TestCase):
    def test_commands(self):
        assets = load("assets")
        for r in load("qualified"):
            with self.subTest(id=r["config_id"]):
                args = shlex.split(command(r, assets, None, None))

                def value(flag):
                    return args[args.index(flag) + 1]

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
        row = load("qualified")[0]
        for field, bad in [("kv", ["invalid", "f16"]), ("units", [0, 0]), ("peak_mandatory_mib", 17000)]:
            with self.assertRaises(AssertionError):
                verify(row | {field: bad}, True)
        changed = copy.deepcopy(row)
        changed["points"][0]["tg"] += 1
        with self.assertRaises(AssertionError):
            verify(changed, True)
        with self.assertRaises(AssertionError):
            verify(load("preliminary")[0], True)

    def test_links(self):
        for folder in (ROOT, ROOT / "data", ROOT / "results"):
            for doc in folder.glob("*.md"):
                for url in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                    if url.startswith("https://"):
                        continue
                    path, _, anchor = url.partition("#")
                    target = doc.parent / path if path else doc
                    self.assertTrue(target.is_file(), url)
                    if anchor:
                        headings = re.findall(r"^#+ (.+)$", target.read_text(), re.M)
                        self.assertIn(
                            anchor, [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings]
                        )
        for chart in (ROOT / "results").glob("*.svg"):
            ElementTree.parse(chart)


if __name__ == "__main__":
    unittest.main()
