import json
import re
import unittest

from tests.helpers import ADD_APP, KIT, ROOT, TempCase, run

SHELL = ROOT / "plugins" / "app-skill-creator" / "skills" / "app-shell"


class AppShellTest(TempCase, unittest.TestCase):
    def test_starter_files_build_with_guide_and_samples(self):
        out = self.tmp / "app.html"
        done = run("build_app.py", "--config", SHELL / "assets" / "shell" / "app.config.json",
                   "--data", SHELL / "assets" / "shell" / "sample-data.json", "--out", out, "--template-dir", KIT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("SAMPLE", done.stdout)
        config = json.loads(re.search(r'id="app-config">(.*?)</script>', out.read_text(encoding="utf-8"), re.S).group(1))
        self.assertEqual(config["dataSource"], "sample")
        self.assertGreaterEqual(len(config["guide"]["steps"]), 3)

    def test_samples_are_all_marked(self):
        data = json.loads((SHELL / "assets" / "shell" / "sample-data.json").read_text(encoding="utf-8"))
        self.assertTrue(data["sample"])
        self.assertTrue(all(item.get("sample") for item in data["items"]))

    def test_skill_points_at_existing_kit_paths(self):
        text = (SHELL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("../add-app/scripts/build_app.py", text)
        self.assertTrue((ADD_APP / "scripts" / "build_app.py").is_file())
        self.assertTrue((KIT / "app-template.html").is_file())


if __name__ == "__main__":
    unittest.main()
