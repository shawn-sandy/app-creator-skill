import json
import os
import shutil
import unittest

from tests.helpers import FIXTURES, TempCase, run, snapshot

RECORD = ".app-skill-creator.json"
START = "<!-- app-skill-creator:start -->"
END = "<!-- app-skill-creator:end -->"


class ScaffoldAppTest(TempCase, unittest.TestCase):
    def scaffold(self, fixture):
        target = self.copy(fixture)
        before = snapshot(target)
        done = run("scaffold_app.py", target, "--app-name", "Recipe box", "--item-noun", "recipe")
        self.assertEqual(done.returncode, 0, done.stderr)
        return target, before

    def test_plugin_target_writes_only_under_create_app(self):
        target, before = self.scaffold("plugin")
        after = snapshot(target)
        for rel, content in before.items():
            self.assertEqual(after[rel], content, rel + " changed")
        added = sorted(set(after) - set(before))
        self.assertTrue(added)
        for rel in added:
            self.assertTrue(rel == RECORD or rel == "skills/create-app" or rel.startswith("skills/create-app/"), rel)
        skill = (target / "skills" / "create-app" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: create-app", skill)
        self.assertIn("Recipe box", skill)
        self.assertNotRegex(skill, r"__[A-Z][A-Z0-9_]*__")
        config = json.loads((target / "skills/create-app/assets/app/app.config.json").read_text())
        self.assertEqual((config["appName"], config["itemNoun"], config["itemNounPlural"]), ("Recipe box", "recipe", "recipes"))

    def test_single_skill_target_appends_one_marked_section(self):
        target, before = self.scaffold("single-skill")
        after = snapshot(target)
        for rel, content in before.items():
            if rel != "SKILL.md":
                self.assertEqual(after[rel], content, rel + " changed")
        original = before["SKILL.md"].decode("utf-8")
        now = after["SKILL.md"].decode("utf-8")
        self.assertTrue(now.startswith(original))
        tail = now[len(original):].strip()
        self.assertTrue(tail.startswith(START) and tail.endswith(END), tail)
        self.assertEqual((now.count(START), now.count(END)), (1, 1))
        self.assertIn("references/create-app.md", tail)
        instructions = (target / "references" / "create-app.md").read_text(encoding="utf-8")
        self.assertFalse(instructions.startswith("---"))
        for rel in ("assets/app/app.js", "assets/app/app-template.html", "scripts/build_app.py", "references/app-data-shape.md"):
            self.assertIn(rel, after)

    def test_existing_file_is_never_overwritten(self):
        target = self.copy("plugin")
        mine = target / "skills" / "create-app" / "SKILL.md"
        mine.parent.mkdir()
        mine.write_text("my own skill")
        before = snapshot(target)
        done = run("scaffold_app.py", target)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("skills/create-app/SKILL.md", done.stderr)
        self.assertEqual(snapshot(target), before)

    def test_second_run_changes_nothing_and_fails(self):
        for fixture in ("plugin", "single-skill"):
            target, _ = self.scaffold(fixture)
            # A developer edit must survive a second run.
            edited = target / json.loads((target / RECORD).read_text())["added"][0]
            edited.write_text("edited by the developer")
            before = snapshot(target)
            done = run("scaffold_app.py", target, "--app-name", "Other")
            self.assertNotEqual(done.returncode, 0, fixture)
            self.assertIn("already has the app feature", done.stdout)
            self.assertEqual(snapshot(target), before, fixture)

    def test_record_lists_every_added_path(self):
        for fixture in ("plugin", "single-skill"):
            target, before = self.scaffold(fixture)
            after = snapshot(target)
            new_files = sorted(rel for rel in set(after) - set(before) if after[rel] is not None and rel != RECORD)
            record = json.loads((target / RECORD).read_text())
            self.assertEqual(record["added"], new_files, fixture)
            self.assertEqual(record["target_type"], fixture)
            self.assertTrue(record["kit_version"])

    def test_remove_restores_the_original_bytes(self):
        for fixture in ("plugin", "single-skill"):
            target, before = self.scaffold(fixture)
            self.assertNotEqual(snapshot(target), before)
            self.assertEqual(run("check_app.py", target).returncode, 0)
            done = run("scaffold_app.py", target, "--remove")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(snapshot(target), before, fixture)
            self.assertEqual(snapshot(target), snapshot(FIXTURES / fixture), fixture)

    def test_remove_restores_a_skill_md_with_no_final_newline(self):
        target = self.copy("single-skill")
        (target / "SKILL.md").write_bytes((target / "SKILL.md").read_bytes().rstrip(b"\n"))
        before = snapshot(target)
        self.assertEqual(run("scaffold_app.py", target).returncode, 0)
        self.assertEqual(run("scaffold_app.py", target, "--remove").returncode, 0)
        self.assertEqual(snapshot(target), before)

    def test_remove_keeps_files_the_developer_added(self):
        target, _ = self.scaffold("plugin")
        mine = target / "skills" / "create-app" / "assets" / "app" / "data.json"
        mine.write_text("{}")
        self.assertEqual(run("scaffold_app.py", target, "--remove").returncode, 0)
        self.assertEqual(mine.read_text(), "{}")

    def test_remove_refuses_a_record_pointing_outside(self):
        target, _ = self.scaffold("plugin")
        outside = self.tmp / "outside.txt"
        outside.write_text("keep me")
        record = json.loads((target / RECORD).read_text())
        record["added"] = ["../outside.txt"]
        (target / RECORD).write_text(json.dumps(record))
        self.assertNotEqual(run("scaffold_app.py", target, "--remove").returncode, 0)
        self.assertEqual(outside.read_text(), "keep me")

    def test_dangling_symlink_is_not_written_through(self):
        target = self.copy("plugin")
        elsewhere = self.tmp / "elsewhere.md"
        link = target / "skills" / "create-app" / "references" / "app-data-shape.md"
        link.parent.mkdir(parents=True)
        os.symlink(str(elsewhere), str(link))
        done = run("scaffold_app.py", target)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse(elsewhere.exists(), "scaffold wrote outside the target")
        self.assertFalse((target / RECORD).exists())

    def test_symlinked_folder_is_refused_cleanly(self):
        target = self.copy("plugin")
        outside = self.tmp / "outside"
        outside.mkdir()
        os.symlink(str(outside), str(target / "skills" / "create-app"))
        done = run("scaffold_app.py", target)
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(list(outside.iterdir()), [])

    def test_remove_with_a_bad_dirs_entry_deletes_nothing(self):
        target, _ = self.scaffold("plugin")
        record = json.loads((target / RECORD).read_text())
        record["dirs"].append("../..")
        (target / RECORD).write_text(json.dumps(record))
        before = snapshot(target)
        self.assertNotEqual(run("scaffold_app.py", target, "--remove").returncode, 0)
        self.assertEqual(snapshot(target), before)

    def test_names_the_generated_files_cannot_hold_are_refused(self):
        # A token-like name would fail check_app; a line break would break the front matter.
        for name in ("__ITEM_NOUN__ box", "Recipe\nbox"):
            target = self.tmp / ("t%d" % len(name))
            shutil.copytree(str(FIXTURES / "plugin"), str(target))
            before = snapshot(target)
            done = run("scaffold_app.py", target, "--app-name", name)
            self.assertNotEqual(done.returncode, 0, repr(name))
            self.assertEqual(snapshot(target), before, repr(name))
        target = self.copy("plugin")
        self.assertNotEqual(run("scaffold_app.py", target, "--item-noun-plural", "a\rb").returncode, 0)

    def test_remove_finishes_when_skill_md_was_deleted(self):
        target, _ = self.scaffold("single-skill")
        (target / "SKILL.md").unlink()
        done = run("scaffold_app.py", target, "--remove")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(snapshot(target), {"references": None, "references/books.csv": snapshot(FIXTURES / "single-skill")["references/books.csv"]})

    def test_linked_record_is_not_written_through(self):
        target = self.copy("plugin")
        elsewhere = self.tmp / "elsewhere.json"
        os.symlink(str(elsewhere), str(target / RECORD))
        done = run("scaffold_app.py", target)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse(elsewhere.exists(), "scaffold wrote the record outside the target")
        self.assertFalse((target / "skills" / "create-app").exists())

    def test_linked_skill_md_is_never_edited(self):
        target = self.copy("single-skill")
        outside = self.tmp / "outside.md"
        outside.write_bytes((target / "SKILL.md").read_bytes())
        original = outside.read_bytes()
        (target / "SKILL.md").unlink()
        os.symlink(str(outside), str(target / "SKILL.md"))
        done = run("scaffold_app.py", target)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(outside.read_bytes(), original)
        self.assertFalse((target / RECORD).exists())
        self.assertFalse((target / "assets").exists())

    def test_remove_does_not_edit_a_skill_md_swapped_for_a_link(self):
        target, _ = self.scaffold("single-skill")
        outside = self.tmp / "outside.md"
        outside.write_bytes((target / "SKILL.md").read_bytes())
        original = outside.read_bytes()
        (target / "SKILL.md").unlink()
        os.symlink(str(outside), str(target / "SKILL.md"))
        before = snapshot(target)
        self.assertNotEqual(run("scaffold_app.py", target, "--remove").returncode, 0)
        self.assertEqual(outside.read_bytes(), original)
        self.assertEqual(snapshot(target), before)

    def test_punctuation_in_the_app_name_keeps_the_front_matter_valid(self):
        target = self.copy("plugin")
        name = 'Recipes: favorites # "best"'
        self.assertEqual(run("scaffold_app.py", target, "--app-name", name).returncode, 0)
        skill = (target / "skills" / "create-app" / "SKILL.md").read_text(encoding="utf-8")
        front = skill.split("---\n")[1]
        description = next(line for line in front.splitlines() if line.startswith("description: "))
        # A double-quoted YAML scalar is also a JSON string, so json reads it back.
        self.assertIn(name, json.loads(description[len("description: "):]))
        self.assertEqual(run("check_app.py", target).returncode, 0)

    def test_neither_target_is_refused(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        done = run("scaffold_app.py", empty)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(snapshot(empty), {})

    def test_check_passes_then_fails_when_a_kit_file_is_missing(self):
        target, _ = self.scaffold("plugin")
        self.assertEqual(run("check_app.py", target).returncode, 0)
        (target / "skills/create-app/assets/app/app.js").unlink()
        done = run("check_app.py", target)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("skills/create-app/assets/app/app.js", done.stdout)

    def test_check_fails_when_the_config_cannot_build(self):
        target, _ = self.scaffold("single-skill")
        (target / "assets/app/app.config.json").write_text('{"appName": "x"}')
        done = run("check_app.py", target)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("itemNoun", done.stdout)

    def test_check_fails_without_a_record(self):
        self.assertNotEqual(run("check_app.py", self.copy("plugin")).returncode, 0)


if __name__ == "__main__":
    unittest.main()
