"""The item vocabulary is compiled away, including in stand-alone games."""
from pathlib import Path
import tempfile
import unittest

from spiel.scene import EXAMPLES, compile_story


class VocabularyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.story = Path(temp.name) / "story.spiel"
        self.lib = self.story.with_name("rules.spiel")
        self.source = (EXAMPLES / "station/station.spiel").read_text()

    def test_import_is_explicit_and_equivalent_to_handwritten_actions(self):
        self.story.write_text(self.source)
        self.story.with_name("inventory.spiel").write_text("invalid local file")
        locations = {}
        compiled = compile_story([self.story], source_map=locations)
        mapped = [s for s in locations.values() if "via " in s]
        self.assertEqual(len(mapped), 2)
        for line in mapped:
            self.assertIn("library/inventory.spiel:", line)
            self.assertIn("story.spiel:", line)
            self.assertTrue(line.endswith("do collect claim_ticket"))
        manual = self.source.replace("import inventory", "").replace(
            '  property pickup "picked up the claim ticket."', "").replace(
            "do collect claim_ticket", 'give claim_ticket\n    notice "picked up the claim ticket."')
        self.story.write_text(manual)
        self.assertEqual(compiled, compile_story([self.story]))

    def test_external_definition_and_literal_text(self):
        self.story.write_text(self.source.replace("import inventory", "").replace(
            "picked up the claim ticket.", "give it to the player."))
        self.lib.write_text("define collect item\n  give it\n  say player pickup of it\n")
        result = compile_story([self.story, self.lib])
        self.assertEqual(compile_story([self.lib, self.story]), result)
        self.assertIn(["say", "player", [["give it to the player."]]], result["code"])

    def test_wrong_item_or_invalid_definition(self):
        for before, after, reason in (
            ("import inventory", "", "unknown definition collect"),
            ("import inventory", "import luggage", "expected import inventory"),
            ("import inventory", "import inventory\nimport inventory", "duplicate import"),
            ("import inventory", "define collect item\n  do collect it", "expected give/remove"),
            ("import inventory", "define collect item", "expected an item definition"),
            ("import inventory", "define collect item\n  give it\nimport inventory", "duplicate definition"),
            ("do collect claim_ticket", "do collect porter", "expected item"),
            ("property pickup", "property claim", "needs property pickup"),
            ("property pickup", 'property pickup "ticket"\n  property pickup', "duplicate property"),
            ("actor porter sprite 2", 'actor porter sprite 2\n  property alias "man"', "on an item"),
            ("picked up the claim ticket.", "x" * 31, "via .*story.spiel:.*notice exceeds"),
            ("on take claim_ticket", "on enter background", "background events cannot"),
            ("on take claim_ticket", "on leave", "leave must be immediate"),
            ("do collect claim_ticket", "do collect", "expected do NAME ITEM"),
        ):
            with self.subTest(after=after):
                self.story.write_text(self.source.replace(before, after))
                with self.assertRaisesRegex(ValueError, reason):
                    compile_story([self.story])
