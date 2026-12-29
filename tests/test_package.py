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
            "ride": "3c9381667566922020f8befe756ee45aff225ccb457071d4a5a67d7ae601c794",
            "station": "e559d902a69aad3e647b6d7f43b0f207bb64728d12c22a9c4b37b82e2b7bf644",
            "lamp": "5971746e6b77ddb7cfac3d534d6e0031b9c34b67f7a8d569f26b3f957241f262",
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
