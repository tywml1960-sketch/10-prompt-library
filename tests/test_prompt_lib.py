import tempfile
import unittest
from pathlib import Path

from prompt_lib import PromptStore, render, variables
from prompt_lib.cli import main


class TestVariables(unittest.TestCase):
    def test_finds_in_order_without_duplicates(self):
        self.assertEqual(variables("مرحبا {{name}}، {{topic}} و{{name}}"), ["name", "topic"])

    def test_render_fills(self):
        self.assertEqual(render("أهلا {{name}}", {"name": "مؤمن"}), "أهلا مؤمن")

    def test_render_missing_raises(self):
        with self.assertRaises(KeyError):
            render("أهلا {{name}}", {})


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = PromptStore(Path(self.tmp.name) / "p.db")

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()


class TestStore(StoreTest):
    def test_save_and_get(self):
        self.store.save("مراجعة كود", "راجع الكود ده: {{code}}", tags=["كود"])
        prompt = self.store.get("مراجعة كود")
        self.assertIsNotNone(prompt)
        self.assertEqual(prompt.tags, ["كود"])
        self.assertEqual(prompt.as_dict()["variables"], ["code"])

    def test_save_updates_existing(self):
        self.store.save("x", "نسخة أولى")
        self.store.save("x", "نسخة تانية")
        self.assertEqual(len(self.store.search()), 1)
        self.assertEqual(self.store.get("x").body, "نسخة تانية")

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            self.store.save("", "نص")

    def test_search_by_text_and_tag(self):
        self.store.save("تلخيص", "لخص النص ده", tags=["كتابة"])
        self.store.save("كود", "اكتب دالة", tags=["برمجة"])
        self.assertEqual(len(self.store.search(query="تلخيص")), 1)
        self.assertEqual(len(self.store.search(tag="برمجة")), 1)
        self.assertEqual(len(self.store.search()), 2)

    def test_delete(self):
        self.store.save("temp", "نص")
        self.assertTrue(self.store.delete("temp"))
        self.assertFalse(self.store.delete("temp"))

    def test_export_markdown(self):
        self.store.save("تلخيص", "لخص {{text}}", tags=["كتابة"])
        markdown = self.store.export_markdown()
        self.assertIn("## تلخيص", markdown)
        self.assertIn("```text", markdown)


class TestCli(StoreTest):
    def test_save_show_flow(self):
        db = str(Path(self.tmp.name) / "cli.db")
        self.assertEqual(main(["--db", db, "save", "تحية", "أهلا {{name}}"]), 0)
        self.assertEqual(main(["--db", db, "show", "تحية", "--set", "name=مؤمن"]), 0)

    def test_show_missing(self):
        db = str(Path(self.tmp.name) / "cli.db")
        self.assertEqual(main(["--db", db, "show", "nope"]), 1)

    def test_render_missing_variable(self):
        self.assertEqual(main(["render", "أهلا {{name}}"]), 2)


if __name__ == "__main__":
    unittest.main()
