"""Check installed resources and the public tools without a PICO-8 executable."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import spiel
from spiel.budget import compressed_size
from spiel.lives import lives
from spiel.scene import EXAMPLES, DEMOS


class PackageTests(unittest.TestCase):
    def test_compiled_cartridges(self):
        expected = {
            "ride": "ce84ab372cd0542f34798af834a27d0baa0877a3dd5ea6846c880532d55c548e",
            "station": "adf51976bac0797cb9198a0dd55bb00a8167df86ea00d1c391fc4fbc1749de88",
            "lamp": "c3e7f2b2d55f6b31e19d94a3413abb17d34365b4399708e658693f0568464178",
        }
        for name, digest in expected.items():
            self.assertEqual(hashlib.sha256(spiel.cartridge(name).encode()).hexdigest(), digest)
        for name in DEMOS:
            self.assertTrue(lives(EXAMPLES / name / f"{name}.lives.spiel"))

    def test_workshop(self):
        with tempfile.TemporaryDirectory() as tmp:
            def cli(*args, error=None):
                result = subprocess.run([sys.executable, "-m", "spiel", *args],
                                        cwd=tmp, text=True, capture_output=True, timeout=15)
                if error:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(error, result.stderr)
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)

                return result.stdout

            cli("example", "ride", "river")
            cli("build", "river/riverbank.spiel", "river/kitchen.spiel", "river/bridge.spiel",
                "--template", "river/ride.p8", "-o", "build/ride.p8")
            self.assertEqual((Path(tmp) / "build/ride.p8").read_text(), spiel.cartridge("ride"))
            cli("build", "river/riverbank.spiel", "river/kitchen.spiel", "river/bridge.spiel",
                "--template", "river/ride.p8", "--compact", "-o", "build/compact.p8")
            compact = spiel.cartridge("ride", compact=True)
            self.assertEqual((Path(tmp) / "build/compact.p8").read_text(), compact)
            self.assertNotEqual(compact, spiel.cartridge("ride"))
            report = cli("budget", "ride")
            custom = cli("budget", "river/riverbank.spiel", "river/kitchen.spiel", "river/bridge.spiel",
                         "--template", "river/ride.p8")
            self.assertEqual(report, custom)
            for cart in (compact, spiel.cartridge("ride")):
                size = len(cart.split("__lua__\n")[1].split("\n__gfx__")[0])
                self.assertIn(f"{size} / 65535", report)
            self.assertNotIn("local data=split(", spiel.cartridge("lamp"))
            cli("example", "lamp", "workshop")
            cli("check", "workshop/lamp.spiel")
            output = Path(tmp) / "build/lamp.p8"
            self.assertFalse(output.exists())
            cli("build", "workshop/lamp.spiel")
            self.assertEqual(output.read_text(), spiel.cartridge("lamp"))
            cli("build", "workshop/lamp.spiel", "-o", "workshop/lamp.p8", error="template")
            (Path(tmp) / "workshop/lamp.spiel").write_text("start nowhere\n")
            cli("build", "workshop/lamp.spiel", error="unknown room")
            self.assertEqual(output.read_text(), spiel.cartridge("lamp"))

    def test_budget_export(self):
        data = bytearray(32768)
        data[0x4300:0x4308] = b"\0pxa\x40\x7f\x08\x11"
        script = "var _cartdat = [\n" + ",".join(map(str, data)) + ",\n];"
        self.assertEqual(compressed_size(script), 0x811)
        for invalid in ("", "var _cartdat=[1,2,3];", script.replace("112,120,97", "1,2,3")):
            with self.assertRaisesRegex(ValueError, "PICO-8"):
                compressed_size(invalid)

    def test_budget_guards(self):
        template = (EXAMPLES / "lamp/lamp.p8").read_text()
        with tempfile.TemporaryDirectory() as tmp:
            story = Path(tmp) / "story.spiel"
            story.write_text("start a\nactor player sprite 1\nroom a\n  place player at 0 0\n"
                             "  on enter\n" + '    say player "01234567890123456789012345678"\n' * 800)
            with self.assertRaisesRegex(ValueError, "Compact story exceeds"):
                spiel.assemble(template, [story], compact=True)
            long = template.replace("-- insert spieler", "--" + "a" * 56000 + "\n-- insert spieler")
            for compact in (False, True):
                with self.assertRaisesRegex(ValueError, "Lua source budget"):
                    spiel.assemble(long, [EXAMPLES / "lamp/lamp.spiel"], compact=compact)

    def test_packer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            program = root / "inventory.spiel"
            asset = root / "count.txt"
            asset.write_text("42")
            program.write_text('pack "count.txt" as counts\n')
            cart = "__lua__\ncounts={\n0\n}\n-- end counts\n__gfx__\n0000\n"
            packers = {"counts": lambda path: [str(int(path.read_text()))]}
            before = cart.replace("\n", "\r\n")
            after = spiel.pack_tables(before, root, [program], packers, require_all=True)
            self.assertEqual(after, before.replace("\r\n0\r\n", "\r\n42\r\n"))
            self.assertEqual(after, spiel.pack_tables(after, root, [program], packers))
            program.write_text('pack "../input" as counts\n')
            with self.assertRaisesRegex(ValueError, "inside the cart"):
                spiel.pack_tables(cart, root, [program], packers)
