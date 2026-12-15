#!/usr/bin/env python3
"""Build one self-contained app page from a config and a data file.

Usage:
  python3 build_app.py --config app.config.json --data data.json --out app.html
  python3 build_app.py --config app.config.json --data data.json --out app.html --standalone

--standalone wraps the page in a full HTML document, for sending as a file.
Leave it off when the page is published as an artifact.
"""
import argparse
import datetime
import html
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
# In a scaffolded skill the template sits in assets/app; in the creator it sits in assets/kit.
TEMPLATE_DIRS = (HERE.parent / "assets" / "app", HERE.parent / "assets" / "kit")
REQUIRED = ("appName", "itemNoun")
OPTIONAL = ("itemNounPlural", "fields", "searchKeys", "filterKey", "emptyHint", "guide")
PLACEHOLDER = re.compile(r"__[A-Z][A-Z0-9_]*__")


def embed(value):
    """JSON that is safe inside a <script> element."""
    try:
        # allow_nan=False: NaN and Infinity are not JSON, and the page could not parse them.
        text = json.dumps(value, ensure_ascii=False, allow_nan=False)
    except ValueError:
        sys.exit("config or data holds a number that is not valid JSON (NaN or Infinity)")
    return text.replace("<", "\\u003c")


def is_list_of(value, kind):
    return isinstance(value, list) and all(isinstance(entry, kind) for entry in value)


def load_json(path, what):
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        sys.exit("cannot read %s %s: %s" % (what, path, err))


def build(config, data, template, app_js, today, standalone=False):
    """Return the page, or exit with a message naming what is wrong."""
    if not isinstance(config, dict):
        sys.exit("config must be a JSON object")
    missing = [key for key in REQUIRED if not str(config.get(key, "")).strip()]
    if missing:
        sys.exit("config is missing: " + ", ".join(missing))
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        sys.exit("data is missing: items (a list, which may be empty)")
    # The page's script trusts these shapes, so a wrong one would leave a blank page.
    if "fields" in config and not (
        is_list_of(config["fields"], dict) and all("key" in f and "label" in f for f in config["fields"])
    ):
        sys.exit("config fields must be a list of {key, label} objects")
    if "searchKeys" in config and not is_list_of(config["searchKeys"], str):
        sys.exit("config searchKeys must be a list of strings")
    if "guide" in config:
        guide = config["guide"]
        if not (isinstance(guide, dict) and is_list_of(guide.get("steps"), str) and guide["steps"]):
            sys.exit("config guide must be an object with steps (a non-empty list of strings)")
        if "title" in guide and not isinstance(guide["title"], str):
            sys.exit("config guide title must be a string")
    for key in ("filterKey", "itemNoun", "itemNounPlural", "emptyHint"):
        if key in config and not isinstance(config[key], str):
            sys.exit("config %s must be a string" % key)
    for index, item in enumerate(data["items"]):
        for key in ("id", "title"):
            if not isinstance(item, dict) or not str(item.get(key, "")).strip():
                sys.exit("data item %d is missing: %s" % (index + 1, key))
        if "tags" in item and not is_list_of(item["tags"], str):
            sys.exit("data item %d: tags must be a list of strings" % (index + 1))
        if "fields" in item and not isinstance(item["fields"], dict):
            sys.exit("data item %d: fields must be an object" % (index + 1))

    # An item's own flag labels that item only; the page counts as sample when every item is one.
    is_sample = bool(data.get("sample")) or (
        bool(data["items"]) and all(item.get("sample") for item in data["items"])
    )
    page_config = {key: config[key] for key in REQUIRED + OPTIONAL if key in config}
    page_config["appName"] = str(config["appName"]).strip()
    page_config["dataSource"] = "sample" if is_sample else "saved"
    page_config["generatedOn"] = today.isoformat()

    values = {
        "__TITLE__": html.escape(page_config["appName"]),
        "__APP_NAME__": html.escape(page_config["appName"]),
        "__GENERATED_ON__": "%d %s" % (today.day, today.strftime("%B %Y")),
        "__CONFIG_JSON__": embed(page_config),
        "__DATA_JSON__": embed({"items": data["items"]}),
        "__APP_JS__": app_js,
    }
    # One pass over the template only: a placeholder nobody fills stops the build, and text that
    # merely looks like a placeholder inside a person's data is left alone.
    unknown = sorted(set(PLACEHOLDER.findall(template)) - set(values))
    if unknown:
        sys.exit("template has placeholders the build does not fill: " + ", ".join(unknown))
    page = PLACEHOLDER.sub(lambda match: values[match.group(0)], template)

    if standalone:
        page = (
            '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            "<style>body{margin:0}</style>\n"
            "</head>\n<body>\n" + page + "\n</body>\n</html>\n"
        )
    return page, is_sample


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", required=True)
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--standalone", action="store_true")
    parser.add_argument("--template-dir", help="folder holding app-template.html and app.js")
    args = parser.parse_args(argv)

    dirs = [pathlib.Path(args.template_dir)] if args.template_dir else TEMPLATE_DIRS
    template_dir = next((d for d in dirs if (d / "app-template.html").is_file()), None)
    if template_dir is None:
        sys.exit("cannot find app-template.html in: " + ", ".join(str(d) for d in dirs))

    config = load_json(args.config, "config")
    data = load_json(args.data, "data")
    page, is_sample = build(
        config,
        data,
        (template_dir / "app-template.html").read_text(encoding="utf-8"),
        (template_dir / "app.js").read_text(encoding="utf-8"),
        datetime.date.today(),
        args.standalone,
    )
    try:
        # Encode before opening the file: a failed build must not empty the last good page.
        payload = page.encode("utf-8")
    except UnicodeEncodeError:
        sys.exit("config or data holds text that cannot be written as UTF-8")
    pathlib.Path(args.out).write_bytes(payload)
    print("Wrote %s" % args.out)
    print("%d items | data: %s" % (len(data["items"]), "SAMPLE (made-up examples)" if is_sample else "saved"))


if __name__ == "__main__":
    main()
