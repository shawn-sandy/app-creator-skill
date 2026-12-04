"""Objective: a scaffolded skill builds a working app page with its own copy of the build script."""
import json
import re
import subprocess
import sys
import unittest

from tests.helpers import TempCase, run


class EndToEndTest(TempCase, unittest.TestCase):
    def build(self, app_dir, data):
        out = self.tmp / "app.html"
        done = subprocess.run(
            [sys.executable, str(app_dir / "scripts" / "build_app.py"),
             "--config", str(app_dir / "assets" / "app" / "app.config.json"),
             "--data", str(data), "--out", str(out), "--standalone"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        return out.read_text(encoding="utf-8")

    def check_page(self, page):
        self.assertTrue(page.startswith("<!doctype html>"))
        self.assertIsNone(re.search(r"__[A-Z][A-Z0-9_]*__", page), "leftover placeholder")
        self.assertRegex(page, r"Built on \d{1,2} [A-Z][a-z]+ \d{4}\.")
        self.assertIn("built into this page", page)
        # Self-contained: the only http text allowed is inside the embedded data block.
        outside_data = re.sub(r'(?s)id="app-data">.*?</script>', "", page)
        self.assertNotRegex(outside_data, r"https?://")
        self.assertNotRegex(outside_data, r"<link|src=|@import|url\(")

    def test_scaffolded_plugin_builds_its_page(self):
        target = self.copy("plugin")
        self.assertEqual(run("scaffold_app.py", target, "--app-name", "Recipe box", "--item-noun", "recipe").returncode, 0)
        self.assertEqual(run("check_app.py", target).returncode, 0)
        app_dir = target / "skills" / "create-app"
        sample = app_dir / "assets" / "app" / "sample-data.json"
        page = self.build(app_dir, sample)
        self.check_page(page)
        self.assertIn("<h1>Recipe box</h1>", page)
        items = json.loads(sample.read_text(encoding="utf-8"))["items"]
        self.assertEqual(len(items), 5)
        for item in items:
            self.assertIn(json.dumps(item["title"]), page)
            self.assertTrue(item["sample"])
        self.assertIn('"dataSource": "sample"', page)
        self.assertIn('"Sample"', page)  # the label app.js puts on each sample item

    def test_scaffolded_single_skill_builds_with_zero_items_and_no_samples(self):
        target = self.copy("single-skill")
        self.assertEqual(run("scaffold_app.py", target).returncode, 0)
        empty = self.tmp / "empty.json"
        empty.write_text('{"items": []}')
        page = self.build(target, empty)
        self.check_page(page)
        self.assertIn('id="app-data">{"items": []}</script>', page)
        self.assertIn('"dataSource": "saved"', page)
        self.assertNotIn("example item", page)
        self.assertIn('id="no-items"', page)


if __name__ == "__main__":
    unittest.main()
