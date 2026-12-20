import json
import plistlib
import unittest

from pack import REFERENCE, compile_pack, read_json, unique_keys


class MenuNotesTests(unittest.TestCase):
    def test_reference_includes_current_menu_notes(self):
        menu = read_json(REFERENCE)["menu"]
        notes = read_json(REFERENCE.with_name("menu-notes.json"))
        self.assertIsInstance(notes, dict)
        self.assertFalse(notes.keys() - menu.keys(), "Remove or rename notes for obsolete menu paths")
        for path, entry in menu.items():
            with self.subTest(path=path):
                self.assertEqual(entry["comments"], [notes[path]] if path in notes else [])


class PackTests(unittest.TestCase):
    reference = {
        "labels": {
            "Bold": {"comments": ["Toolbar item to toggle bold"]},
            "title": {"comments": []},
            "Item": {"comments": []},
            "Column": {"comments": []},
            "JavaScript evaluation failed at line %d, column %d: %@": {"comments": []},
        },
        "menu": {
            "File > Open Recent": {"comments": ["Recent documents"], "ids": ["item.title", "submenu.title"]},
        },
    }

    def test_partial_pack_expands_menu_paths(self):
        source = {"labels": {"Bold": "Gras"}, "menu": {"File > Open Recent": "Ouvrir un élément récent"}}
        data = compile_pack("fr-CA", source, self.reference)
        pack = plistlib.loads(data, fmt=plistlib.FMT_XML)

        self.assertEqual(list(pack), ["version", "language", "labels", "menu"])
        self.assertEqual(pack["language"], "fr-CA")
        self.assertEqual(pack["labels"], source["labels"])
        self.assertEqual(pack["menu"], {
            "item.title": "Ouvrir un élément récent",
            "submenu.title": "Ouvrir un élément récent",
        })

    def test_xml_preserves_text_and_is_stable_across_source_order(self):
        labels = {"Item": "Élément", "Bold": "Gras & <fort>\n第二行"}
        source = {"labels": labels, "menu": {"File > Open Recent": "A > B & C"}}
        data = compile_pack("fr", source, self.reference)
        pack = plistlib.loads(data, fmt=plistlib.FMT_XML)
        self.assertEqual(pack["labels"], labels)
        self.assertEqual(pack["menu"]["item.title"], "A > B & C")
        source["labels"] = dict(reversed(labels.items()))
        self.assertEqual(data, compile_pack("fr", source, self.reference))

    def test_xml_rejects_characters_it_cannot_preserve(self):
        for character in ("\x00", "\r", "\ufffe", "\uffff"):
            source = {"labels": {}, "menu": {"File > Open Recent": f"A{character}B"}}
            with self.subTest(character=character), self.assertRaisesRegex(ValueError, "File > Open Recent"):
                compile_pack("fr", source, self.reference)

    def test_reference_requires_structured_comments(self):
        for entry in (["Old comment"], {}, {"comments": "text"}, {"comments": [" "]}, {"comments": [1]}):
            reference = {**self.reference, "labels": {"Bold": entry}}
            with self.subTest(entry=entry), self.assertRaisesRegex(ValueError, "comments"):
                compile_pack("fr", {"labels": {"Bold": "Gras"}, "menu": {}}, reference)

    def test_duplicate_menu_ids(self):
        source = {"labels": {}, "menu": {"File": "Fichier", "Window": "Fenêtre"}}
        for menu in (
            {"File": ["a.title"], "Window": ["a.title"]},
            {"File": ["a.title", "a.title"], "Window": ["b.title"]},
        ):
            entries = {path: {"comments": [], "ids": ids} for path, ids in menu.items()}
            with self.subTest(menu=menu), self.assertRaisesRegex(ValueError, "duplicate menu ID"):
                compile_pack("fr", source, {"labels": {}, "menu": entries})

    def test_partial_translation_still_checks_untranslated_menu_paths(self):
        source = {"labels": {"Bold": "Gras"}, "menu": {}}
        for ids in ([], "item.title", [None], [".title"], ["item.action"], ["item.title\n"]):
            reference = {**self.reference, "menu": {"File": {"comments": [], "ids": ids}}}
            with self.subTest(ids=ids), self.assertRaisesRegex(ValueError, "menu ID"):
                compile_pack("fr", source, reference)

    def test_format_arguments(self):
        key = "JavaScript evaluation failed at line %d, column %d: %@"
        source = {"labels": {key: "%3$@ (%1$d, %2$d)"}, "menu": {}}
        compile_pack("fr", source, self.reference)
        for value in ("%d %d", "%d %d %d", "%3$@ %1$d %1$d", "%@ %d %d", "%1$d %2$d %@"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "expected"):
                compile_pack("fr", {"labels": {key: value}, "menu": {}}, self.reference)

    def test_invalid_snippets(self):
        for key, value in [("title", "a]"), ("Item", "a|b"), ("Column", "a\nb"), ("Item", "#{1}")]:
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "delimiter"):
                compile_pack("fr", {"labels": {key: value}, "menu": {}}, self.reference)

    def test_invalid_sources(self):
        for labels in ({}, {"Bold": " "}, {"Bold": 42}, {"Restore Default Language": "Override"}):
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                compile_pack("fr", {"labels": labels, "menu": {}}, self.reference)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            json.loads('{"Bold": "a", "Bold": "b"}', object_pairs_hook=unique_keys)


if __name__ == "__main__":
    unittest.main()
