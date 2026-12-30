"""Select a playthrough and inspect it without touching the game."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zlib

from spiel.backstage import frame_png
from spiel.lives import PICO8


class LivesCliTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def cli(self, *args, error=None, native=False):
        env = os.environ.copy()
        if not native:
            env["PICO8_BIN"] = str(self.root / "no-pico8")
        result = subprocess.run([sys.executable, "-m", "spiel", *args],
                                cwd=self.root, text=True, capture_output=True, env=env, timeout=30)
        if error:
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn(error, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_inspect(self):
        trace = dict(demo=None, life="dock", seed=5, inputs=[18, 0, 1, 0],
                     states=[{"room": "boat", "at.player": "0x000a.8000,0x000f.0000",
                              "speaker": "kid", "flag.arrived": "false"},
                             {"room": "boat", "flag.arrived": "false"},
                             {"room": "bank", "flag.arrived": "true"}],
                     checks=[[3, "room", "kitchen", "dock.spiel:6"], [4, "room", "bank", "dock.spiel:8"]])
        path = self.root / "life.json"
        path.write_text(json.dumps(trace))
        overview = self.cli("inspect", path)
        self.cli("inspect", path, "--trace", error="spiel test --trace")
        self.assertIn("3/4 ticks captured", overview)
        self.assertIn("Incomplete recording", overview)
        self.assertIn("dock.spiel:6: tick 3 expected room=kitchen, got bank", overview)
        self.assertNotIn("dock.spiel:8", overview)
        self.assertIn("right+z", overview)
        self.assertIn("speaker=-", overview)
        self.assertIn("flag.arrived=true", overview)
        self.assertNotIn("flag.arrived=false", overview)
        watch = self.cli("inspect", path, "--watch", "flag.arrived")
        self.assertIn("flag.arrived=false", watch)
        self.assertNotIn("speaker", watch)
        self.assertNotIn("2  boat", watch)
        tick = self.cli("inspect", path, "--at", "1", "--watch", "at.player")
        self.assertIn("at.player=10.5,15", tick)
        self.assertNotIn("flag.arrived", tick)
        for arg in ("0", "4"):
            self.cli("inspect", path, "--at", arg, error="captured ticks")
        self.cli("inspect", path, "--watch", "flag.unknown", error="never recorded")
        self.assertEqual(json.loads(path.read_text()), trace)
        for changes, reason in ((dict(states=[None]), "state trace"),
                                (dict(inputs=[64]), "button tape"),
                                (dict(checks=[[0, "room", "bank", "x"]]), "checkpoint tick")):
            path.write_text(json.dumps(dict(trace, **changes)))
            self.cli("inspect", path, error=reason)

    def test_trace_offline(self):
        record = dict(demo="ride", life="entry", seed=1, inputs=[0, 0, 0, 0],
                      states=[{"room": "dock", "flag.guest": "false"},
                              {"room": "dock", "flag.guest": "true"},
                              {"room": "dock", "flag.guest": "true"}], checks=[],
                      source_map={"1": "a.spiel:4  if guest", "3": "a.spiel:6  set guest"},
                      steps=[[0, "1", "entry", "skipped"], [1, "2", "action"],
                             [2, "3", "background"], [4, "1", "cutscene", "entered"]])
        path = self.root / "trace.json"
        path.write_text(json.dumps(record))
        overview = self.cli("inspect", path, "--trace")
        self.assertIn("Game start", overview)
        self.assertIn("a.spiel:4  if guest  [skipped]", overview)
        self.assertIn("a.spiel:6  set guest", overview)
        self.assertIn("Incomplete tick", overview)
        self.assertIn("cutscene", overview)
        self.assertNotIn("action", overview)
        tick = self.cli("inspect", path, "--trace", "--at", "2", "--watch", "flag.guest")
        self.assertIn("flag.guest=true", tick)
        self.assertIn("background", tick)
        self.assertNotIn("if guest", tick)
        self.assertIn("No SPIEL instruction", self.cli("inspect", path, "--trace", "--at", "3"))
        for bad in ({"source_map": []}, {"steps": {}}, {"steps": [[2, "1", "unknown"]]},
                    {"steps": [[2, "1", "entry"], [1, "1", "entry"]]}):
            path.write_text(json.dumps(dict(record, **bad)))
            self.cli("inspect", path, "--trace", error="Invalid SPIEL")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_custom_trace(self):
        self.cli("example", "lamp", "attic")
        self.cli("build", "attic/lamp.spiel", "--compact")
        self.cli("test", "--source", "attic/lamp.spiel", "--compact", "--trace",
                 "--lives", "attic/lamp.lives.spiel", "--life", "last_boat", "--output", "trace", native=True)
        path = self.root / "trace/cart-last_boat-1.json"
        cart = self.root / "build/lamp.p8"
        self.assertNotIn("_spiel_trace", cart.read_text())
        self.assertNotIn("attic/lamp.spiel", cart.read_text())
        # Offline inspection must not need the source tree after the recording.
        (self.root / "attic/lamp.spiel").write_text("changed\n")
        trace = self.cli("inspect", path, "--trace")
        self.assertIn("attic/lamp.spiel:18  unless has key  [entered]", trace)
        self.assertIn("attic/lamp.spiel:22  give key", trace)
        self.assertNotIn("where did i put", trace)
        self.cli("test", "--replay", path, "--cart", cart, native=True)
        self.cli("inspect", path, "--trace", "--cart", cart, "--at", "9", "--png", "ok.png", native=True)
        record = json.loads(path.read_text())
        record["steps"][0][1] = "99"
        path.write_text(json.dumps(record))
        self.cli("test", "--replay", path, "--cart", cart, native=True, error="recorded SPIEL instructions")

    def test_frame_buffer(self):
        rows = ["0123456789abcdef" * 8] * 128
        image = frame_png(rows)
        self.assertEqual(image[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(image[16:26], bytes.fromhex("00000080 00000080 04 03"))
        pixels = zlib.decompress(image.split(b"IDAT", 1)[1])
        self.assertEqual(pixels, (b"\x00" + bytes.fromhex(rows[0])) * 128)
        with self.assertRaisesRegex(ValueError, "framebuffer"):
            frame_png(rows[:-1])
        with self.assertRaisesRegex(ValueError, "framebuffer"):
            frame_png([" " * 128] + rows[1:])

    def test_selection_errors(self):
        self.cli("test", "--life", "two_rows", error="requires --demo")
        self.cli("test", "--cart", "custom.p8", "--life", "two_rows", error="--lives")
        self.cli("test", "--demo", "ride", "--life", "absent", "--output", "runs", error="two_rows")
        self.assertFalse((self.root / "runs").exists())
        self.cli("test", "--demo", "ride", "--life", "two_rows", "--seeds", "2", error="--first-seed")
        self.cli("test", "--replay", "missing", "--life", "monkey", error="not allowed")
        self.cli("test", "--replay", "missing", "--compact", error="--compact applies")
        self.cli("test", "--cart", "missing", "--compact", error="--compact applies")
        self.cli("test", "--cart", "missing", "--trace", error="--source")
        self.cli("test", "--replay", "missing", "--trace", error="--source")
        self.cli("test", "--template", "a.p8", error="--template requires")
        self.cli("test", "--source", "a.spiel", "--life", "bad", error="--lives")
        self.cli("test", "--source", "a.spiel", "--replay", "trace", error="compiled --cart")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_single_life(self):
        self.cli("test", "--demo", "lamp", "--compact", "--life", "last_boat", "--first-seed", "9",
                 "--output", "runs", native=True)
        recording = self.root / "runs/lamp-last_boat-9.json"
        self.assertEqual(list(recording.parent.iterdir()), [recording])
        self.assertIn("has.key=true", self.cli("inspect", recording))
        self.assertTrue(json.loads(recording.read_text())["compact"])
        self.assertIn("Verified", self.cli("test", "--replay", recording, native=True))
        self.cli("build", "lamp")
        self.cli("test", "--cart", "build/lamp.p8", "--life", "monkey", "--frames", "23",
                 "--output", "random", native=True)
        other = self.root / "random/cart-monkey-1.json"
        self.assertEqual(list(other.parent.iterdir()), [other])
        self.assertIn("23/23 ticks captured", self.cli("inspect", other))
        self.cli("inspect", other, "--png", "shot.png", error="--at")
        self.cli("inspect", other, "--at", "8", "--png", "shot.png", error="--cart")
        args = ("inspect", other, "--cart", "build/lamp.p8", "--at", "8", "--png", "shot.png")
        self.cli(*args, native=True)
        original = (self.root / "shot.png").read_bytes()
        self.assertTrue(original.startswith(b"\x89PNG"))
        self.cli(*args, error="already exists")
        self.assertEqual((self.root / "shot.png").read_bytes(), original)
        # A crash after the captured tick is inspectable. Earlier divergence is fatal.
        record = json.loads(other.read_text())
        record["states"] = record["states"][:9]
        other.write_text(json.dumps(record))
        self.cli(*args[:-1], "partial.png", native=True)
        self.assertEqual((self.root / "partial.png").read_bytes(), original)
        record["states"][2]["room"] = "wrong"
        other.write_text(json.dumps(record))
        self.cli(*args[:-1], "wrong.png", native=True, error="diverged on tick 3")
        self.assertFalse((self.root / "wrong.png").exists())
