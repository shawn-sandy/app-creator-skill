import json
import re
import unittest

from tests.helpers import KIT, TempCase, run


class BuildAppTest(TempCase, unittest.TestCase):
    def build(self, config=None, data=None, *extra):
        config_path, data_path, out = self.tmp / "c.json", self.tmp / "d.json", self.tmp / "app.html"
        config_path.write_text(json.dumps({"appName": "Recipe box", "itemNoun": "recipe"} if config is None else config))
        data_path.write_text(json.dumps({"items": [{"id": "1", "title": "Lentil soup"}]} if data is None else data))
        done = run("build_app.py", "--config", config_path, "--data", data_path, "--out", out, *extra)
        return done, (out.read_text(encoding="utf-8") if out.exists() else None)

    def embedded(self, page, block):
        return json.loads(re.search(r'id="%s">(.*?)</script>' % block, page, re.S).group(1))

    def test_valid_config_and_data(self):
        done, page = self.build()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("<h1>Recipe box</h1>", page)
        self.assertEqual(self.embedded(page, "app-data")["items"][0]["title"], "Lentil soup")
        config = self.embedded(page, "app-config")
        self.assertEqual(config["dataSource"], "saved")
        self.assertRegex(config["generatedOn"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertIsNone(re.search(r"__[A-Z][A-Z0-9_]*__", page))

    def test_missing_required_key_is_named(self):
        done, page = self.build(config={"appName": "Recipe box"})
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("itemNoun", done.stderr)
        self.assertIsNone(page)

    def test_zero_items_builds(self):
        done, page = self.build(data={"items": []})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.embedded(page, "app-data"), {"items": []})

    def test_data_without_items_list_fails(self):
        done, _ = self.build(data={"recipes": []})
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("items", done.stderr)

    def test_closing_script_tag_is_escaped(self):
        evil = "</script><script>alert(1)</script>"
        done, page = self.build(data={"items": [{"id": "1", "title": evil}]})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn(evil, page)
        self.assertEqual(self.embedded(page, "app-data")["items"][0]["title"], evil)

    def test_app_name_is_html_escaped(self):
        _, page = self.build(config={"appName": "<b>Box</b>", "itemNoun": "recipe"})
        self.assertNotIn("<h1><b>Box</b></h1>", page)
        self.assertIn("&lt;b&gt;Box&lt;/b&gt;", page)

    def test_placeholder_text_in_data_is_left_alone(self):
        done, page = self.build(data={"items": [{"id": "1", "title": "__APP_JS__ and __MADE_UP__"}]})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.embedded(page, "app-data")["items"][0]["title"], "__APP_JS__ and __MADE_UP__")

    def test_sample_data_is_marked(self):
        done, page = self.build(data={"sample": True, "items": [{"id": "1", "title": "x", "sample": True}]})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.embedded(page, "app-config")["dataSource"], "sample")

    def test_malformed_optional_values_are_named(self):
        cases = (
            (None, {"items": [{"id": "1", "title": "x", "tags": "soup"}]}, "tags"),
            (None, {"items": [{"id": "1", "title": "x", "fields": ["a"]}]}, "fields"),
            ({"appName": "a", "itemNoun": "b", "fields": "course"}, None, "fields"),
            ({"appName": "a", "itemNoun": "b", "fields": ["course"]}, None, "fields"),
            ({"appName": "a", "itemNoun": "b", "searchKeys": "title"}, None, "searchKeys"),
            ({"appName": "a", "itemNoun": "b", "filterKey": 3}, None, "filterKey"),
        )
        for config, data, named in cases:
            done, page = self.build(config, data)
            self.assertNotEqual(done.returncode, 0, named)
            self.assertIn(named, done.stderr)
            self.assertNotIn("Traceback", done.stderr)

    def test_not_a_number_is_refused(self):
        data_path = self.tmp / "nan.json"
        data_path.write_text('{"items": [{"id": "1", "title": "x", "fields": {"n": NaN}}]}')
        config_path = self.tmp / "c.json"
        config_path.write_text('{"appName": "a", "itemNoun": "b"}')
        done = run("build_app.py", "--config", config_path, "--data", data_path, "--out", self.tmp / "o.html")
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn("Traceback", done.stderr)
        self.assertFalse((self.tmp / "o.html").exists())

    def test_one_sample_item_does_not_mark_saved_items_as_sample(self):
        mixed = {"items": [{"id": "1", "title": "mine"}, {"id": "2", "title": "example", "sample": True}]}
        done, page = self.build(data=mixed)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.embedded(page, "app-config")["dataSource"], "saved")
        _, page = self.build(data={"items": [{"id": "2", "title": "example", "sample": True}]})
        self.assertEqual(self.embedded(page, "app-config")["dataSource"], "sample")

    def test_failed_build_keeps_the_last_good_page(self):
        out = self.tmp / "app.html"
        out.write_text("last good page")
        done, page = self.build(data={"items": [{"id": "1", "title": "\ud800"}]})
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(page, "last good page")

    def test_standalone_wraps_a_full_document(self):
        _, bare = self.build()
        _, full = self.build(None, None, "--standalone")
        self.assertFalse(bare.startswith("<!doctype html>"))
        self.assertTrue(full.startswith("<!doctype html>"))
        self.assertTrue(full.rstrip().endswith("</html>"))

    def test_leftover_placeholder_fails(self):
        template_dir = self.tmp / "tpl"
        template_dir.mkdir()
        (template_dir / "app.js").write_text("")
        (template_dir / "app-template.html").write_text(
            (KIT / "app-template.html").read_text(encoding="utf-8") + "<p>__NOT_FILLED__</p>"
        )
        done, page = self.build(None, None, "--template-dir", template_dir)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("__NOT_FILLED__", done.stderr)
        self.assertIsNone(page)


if __name__ == "__main__":
    unittest.main()


class GuideTest(TempCase, unittest.TestCase):
    def build(self, guide):
        config_path, data_path, out = self.tmp / "c.json", self.tmp / "d.json", self.tmp / "app.html"
        config_path.write_text(json.dumps({"appName": "Recipe box", "itemNoun": "recipe", "guide": guide}))
        data_path.write_text(json.dumps({"items": []}))
        done = run("build_app.py", "--config", config_path, "--data", data_path, "--out", out)
        return done, (out.read_text(encoding="utf-8") if out.exists() else None)

    def test_guide_is_embedded(self):
        done, page = self.build({"title": "Start here", "steps": ["Search", "Filter"]})
        self.assertEqual(done.returncode, 0, done.stderr)
        config = json.loads(re.search(r'id="app-config">(.*?)</script>', page, re.S).group(1))
        self.assertEqual(config["guide"], {"title": "Start here", "steps": ["Search", "Filter"]})
        self.assertIn('id="guide"', page)

    def test_guide_without_steps_fails(self):
        for guide in ({"title": "Start here"}, {"steps": []}, {"steps": [1]}, ["Search"], {"steps": ["a"], "title": 2}):
            done, page = self.build(guide)
            self.assertNotEqual(done.returncode, 0, guide)
            self.assertIn("guide", done.stderr)
            self.assertIsNone(page)
