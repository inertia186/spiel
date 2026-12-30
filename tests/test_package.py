"""Check installed resources and the public tools without a PICO-8 executable."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import spiel
from spiel.lives import lives
from spiel.scene import EXAMPLES, DEMOS


class PackageTests(unittest.TestCase):
    def test_compiled_cartridges(self):
        expected = {
            "ride": "1781edf5976a8c76815e40304fd1ea93b688cc2b0b1eaa239c9b7c185a35b235",
            "station": "9b700196ce52bdac0c21aeaba98376967814d3b05b884d1df5ce44c2457bb055",
            "lamp": "badb15fbaa7fd4540fec6e1530576f57081bc801ae09086761e4776bd980f474",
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
