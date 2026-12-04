import json
import os
import unittest

from tests.helpers import TempCase, run, snapshot


class InspectFolderTest(TempCase, unittest.TestCase):
    def inspect(self, folder):
        done = run("inspect_folder.py", folder)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_plugin_detection_names_both_skills_and_reads_fields(self):
        target = self.copy("plugin")
        before = snapshot(target)
        summary = self.inspect(target)
        self.assertEqual(summary["target_type"], "plugin")
        self.assertEqual([s["name"] for s in summary["skills"]], ["list-recipes", "save-recipe"])
        self.assertIn("Lists the recipes", summary["skills"][0]["description"])
        recipes = next(s for s in summary["samples"][".json"] if s["path"] == "data/recipes.json")
        self.assertEqual(recipes["fields"]["title"], "Lentil soup")
        self.assertEqual(sorted(recipes["fields"]), ["course", "minutes", "source", "title"])
        self.assertEqual(snapshot(target), before, "inspect must not write")

    def test_single_skill_detection_reads_csv_and_front_matter(self):
        summary = self.inspect(self.copy("single-skill"))
        self.assertEqual(summary["target_type"], "single-skill")
        self.assertEqual(summary["skills"][0]["name"], "reading-list")
        self.assertEqual(summary["samples"][".csv"][0]["fields"], {"title": "A Made-Up Book", "author": "Nobody Real", "shelf": "To read"})
        self.assertEqual(summary["samples"][".md"][0]["fields"]["name"], "reading-list")
        self.assertEqual(summary["file_counts"], {".csv": 1, ".md": 1})

    def test_folder_that_is_neither(self):
        (self.tmp / "notes.txt").write_text("hello")
        summary = self.inspect(self.tmp)
        self.assertEqual((summary["target_type"], summary["skills"]), ("neither", []))

    def test_file_over_the_size_cap_is_skipped(self):
        (self.tmp / "big.json").write_text(json.dumps({"secret_field": "x" * (201 * 1024)}))
        (self.tmp / "small.json").write_text(json.dumps({"kept_field": 1}))
        done = run("inspect_folder.py", self.tmp)
        self.assertNotIn("secret_field", done.stdout)
        summary = json.loads(done.stdout)
        self.assertEqual([s["path"] for s in summary["samples"][".json"]], ["small.json"])
        self.assertEqual(summary["skipped"][0]["path"], "big.json")

    def test_long_values_are_truncated_and_samples_are_capped(self):
        for n in range(5):
            (self.tmp / ("f%d.json" % n)).write_text(json.dumps({"k": "y" * 500}))
        summary = self.inspect(self.tmp)
        self.assertEqual(len(summary["samples"][".json"]), 3)
        self.assertLessEqual(len(summary["samples"][".json"][0]["fields"]["k"]), 80)
        self.assertEqual(summary["file_counts"][".json"], 5)

    def test_unreadable_data_files_do_not_stop_the_summary(self):
        (self.tmp / "nul.csv").write_bytes(b"a,b\n1,\x00\n")
        (self.tmp / "deep.json").write_text("[" * 100000)
        (self.tmp / "good.json").write_text(json.dumps({"kept_field": 1}))
        summary = self.inspect(self.tmp)
        self.assertEqual([s["path"] for s in summary["samples"][".json"]], ["good.json"])

    def test_symlink_pointing_outside_is_not_followed(self):
        inside = self.tmp / "inside"
        outside = self.tmp / "outside"
        inside.mkdir()
        (outside / "deep").mkdir(parents=True)
        (outside / "secret.json").write_text(json.dumps({"outside_field": "leak"}))
        (outside / "deep" / "more.json").write_text(json.dumps({"deep_field": "leak"}))
        os.symlink(str(outside / "secret.json"), str(inside / "link.json"))
        os.symlink(str(outside / "deep"), str(inside / "linkdir"))
        done = run("inspect_folder.py", inside)
        self.assertEqual(done.returncode, 0, done.stderr)
        for leaked in ("outside_field", "deep_field", "leak"):
            self.assertNotIn(leaked, done.stdout)
        self.assertEqual(json.loads(done.stdout)["samples"], {})


if __name__ == "__main__":
    unittest.main()
