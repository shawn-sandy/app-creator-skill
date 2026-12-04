#!/usr/bin/env python3
"""Add the app feature to a skill or plugin, or remove it again.

Usage:
  python3 scaffold_app.py <target> [--app-name "Recipe box"] [--item-noun recipe] [--item-noun-plural recipes]
  python3 scaffold_app.py <target> --remove

A plugin target (.claude-plugin/plugin.json and a skills/ folder) gets one new skill folder,
skills/create-app/. A single-skill target (SKILL.md at its root) gets files under assets/app/,
references/ and scripts/, plus one marked section appended to SKILL.md.

Only adds. It refuses to overwrite a file, records every path it added in
.app-skill-creator.json, and --remove undoes exactly what that record lists.
"""
import argparse
import json
import os
import pathlib
import re
import shutil
import sys

KIT_VERSION = "0.1.0"
RECORD = ".app-skill-creator.json"
START = "<!-- app-skill-creator:start -->"
END = "<!-- app-skill-creator:end -->"
HERE = pathlib.Path(__file__).resolve().parent
KIT = HERE.parent / "assets" / "kit"


def target_type(target):
    """'plugin', 'single-skill' or None."""
    if (target / ".claude-plugin" / "plugin.json").is_file() and (target / "skills").is_dir():
        return "plugin"
    if (target / "SKILL.md").is_file():
        return "single-skill"
    return None


def target_name(target, kind):
    if kind == "plugin":
        try:
            return json.loads((target / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["name"]
        except (ValueError, KeyError, OSError):
            pass
    return target.name


def strip_front_matter(text):
    return re.sub(r"\A---\n.*?\n---\n+", "", text, count=1, flags=re.S)


def plan(target, kind, names):
    """Return {relative path: text} for every file the scaffold adds."""
    app_dir = "skills/create-app" if kind == "plugin" else "."
    instructions = (KIT / "create-app.SKILL.md").read_text(encoding="utf-8")
    tokens = {
        "__APP_NAME__": names["appName"],
        "__ITEM_NOUN__": names["itemNoun"],
        "__ITEM_NOUN_PLURAL__": names["itemNounPlural"],
        "__TARGET_NAME__": target_name(target, kind),
        "__APP_DIR__": "<skill-dir>",
    }
    # One pass, so a name that happens to look like a token is kept as typed.
    instructions = re.sub("|".join(map(re.escape, tokens)), lambda match: tokens[match.group(0)], instructions)
    # Names are typed by a person, so quote the description: a bare ": " or "#" would break the
    # front matter and the command would not load. A JSON string is a valid YAML scalar.
    instructions = re.sub(
        r"(?m)\A(---\n(?:.*\n)*?description: )(.*)$",
        lambda match: match.group(1) + json.dumps(match.group(2), ensure_ascii=False),
        instructions,
        count=1,
    )
    where = "the folder that holds this file" if kind == "plugin" else "this skill's root folder, one level above this file"
    instructions = instructions.replace(
        "All paths below are inside `<skill-dir>`.",
        "All paths below are inside `<skill-dir>`, which is %s." % where,
    )

    config = json.loads((KIT / "app.config.json").read_text(encoding="utf-8"))
    config.update(names)

    files = {
        "assets/app/app-template.html": (KIT / "app-template.html").read_text(encoding="utf-8"),
        "assets/app/app.js": (KIT / "app.js").read_text(encoding="utf-8"),
        "assets/app/app.config.json": json.dumps(config, indent=2, ensure_ascii=False) + "\n",
        "assets/app/sample-data.json": (KIT / "sample-data.json").read_text(encoding="utf-8"),
        "references/app-data-shape.md": (KIT / "app-data-shape.md").read_text(encoding="utf-8"),
        "scripts/build_app.py": (HERE / "build_app.py").read_text(encoding="utf-8"),
    }
    if kind == "plugin":
        files["SKILL.md"] = instructions
    else:
        files["references/create-app.md"] = strip_front_matter(instructions)
    return app_dir, {(pathlib.PurePosixPath(app_dir) / rel).as_posix(): text for rel, text in files.items()}


def add(target, names):
    kind = target_type(target)
    if kind is None:
        sys.exit("%s is neither a plugin (.claude-plugin/plugin.json and skills/) nor a skill (SKILL.md)" % target)
    record_path = target / RECORD
    skill_md = target / "SKILL.md"
    # A link here would send the record, or the SKILL.md edit, to a file outside the target.
    for path in (record_path, skill_md):
        if path.is_symlink():
            sys.exit("%s is a link, nothing was changed" % path.name)
    if record_path.exists():
        record = json.loads(record_path.read_text(encoding="utf-8"))
        print("%s already has the app feature (kit %s). Nothing was changed." % (target, record.get("kit_version")))
        print("It added:")
        for rel in record.get("added", []):
            print("  " + rel)
        sys.exit(1)

    app_dir, files = plan(target, kind, names)
    # lexists, not exists: a dangling link counts as there, or the write would follow it out.
    existing = [rel for rel in files if os.path.lexists(str(target / rel))]
    if existing:
        sys.exit("refusing to overwrite, nothing was changed. Already there: " + ", ".join(sorted(existing)))
    linked = sorted({
        parent.as_posix()
        for rel in files
        for parent in pathlib.PurePosixPath(rel).parents
        if str(parent) != "." and (target / parent).is_symlink()
    })
    if linked:
        sys.exit("refusing to write through a linked folder, nothing was changed: " + ", ".join(linked))
    if kind == "single-skill" and START in skill_md.read_text(encoding="utf-8"):
        sys.exit("SKILL.md already has an app-skill-creator section, nothing was changed")

    dirs = []
    for rel in sorted(files):
        path = target / rel
        for parent in reversed(path.relative_to(target).parents):
            if str(parent) != "." and not (target / parent).exists():
                (target / parent).mkdir()
                dirs.append(parent.as_posix())
        with path.open("x", encoding="utf-8") as handle:  # "x" fails rather than overwrite
            handle.write(files[rel])

    record = {"kit_version": KIT_VERSION, "target_type": kind, "app_dir": app_dir, "added": sorted(files), "dirs": dirs}
    if kind == "single-skill":
        original = skill_md.read_text(encoding="utf-8")
        appended = (
            ("" if original.endswith("\n") else "\n")
            + "\n" + START + "\n## Create app\n\n"
            + "When the person asks to create, build or update their app, follow `references/create-app.md`.\n"
            + END + "\n"
        )
        # newline="": write the recorded text byte for byte, so --remove can match it on Windows.
        with skill_md.open("a", encoding="utf-8", newline="") as handle:
            handle.write(appended)
        record["skill_md_appended"] = appended
    with record_path.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(record, indent=2) + "\n")

    print("Added the app feature to %s (%s):" % (target, kind))
    for rel in sorted(files):
        print("  " + rel)
    if kind == "single-skill":
        print("  SKILL.md (one marked section appended)")
    print("  " + RECORD)


def remove(target):
    record_path = target / RECORD
    for path in (record_path, target / "SKILL.md"):
        if path.is_symlink():
            sys.exit("%s is a link, nothing was removed" % path.name)
    if not record_path.is_file():
        sys.exit("%s has no %s record, nothing to remove" % (target, RECORD))
    record = json.loads(record_path.read_text(encoding="utf-8"))
    root = target.resolve()
    # The record is a file in someone's folder: never let it point outside that folder.
    # Every path is checked before anything is deleted, so a bad record removes nothing.
    for rel in record.get("added", []) + record.get("dirs", []):
        if root not in (target / rel).resolve().parents:
            sys.exit("record lists a path outside the target, nothing was removed: " + rel)
    for rel in record.get("added", []):
        path = target / rel
        if path.is_file():
            path.unlink()
    for rel in sorted(record.get("dirs", []), key=len, reverse=True):
        path = target / rel
        pycache = path / "__pycache__"
        if pycache.is_dir():
            shutil.rmtree(pycache)
        if path.is_dir() and not any(path.iterdir()):
            path.rmdir()
        elif path.is_dir():
            print("kept %s: it holds files the scaffold did not add" % rel)
    appended = record.get("skill_md_appended")
    skill_md = target / "SKILL.md"
    if appended and skill_md.is_file():
        text = skill_md.read_bytes().decode("utf-8")
        if appended in text:
            text = text.replace(appended, "", 1)
        else:
            text = re.sub(r"\n?" + re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", text, flags=re.S)
        skill_md.write_bytes(text.encode("utf-8"))
    record_path.unlink()
    print("Removed the app feature from %s" % target)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target")
    parser.add_argument("--app-name", default="My app")
    parser.add_argument("--item-noun", default="item")
    parser.add_argument("--item-noun-plural")
    parser.add_argument("--remove", action="store_true")
    args = parser.parse_args(argv)
    target = pathlib.Path(args.target)
    if not target.is_dir():
        sys.exit("%s is not a folder" % target)
    if args.remove:
        remove(target)
        return
    names = {
        "appName": args.app_name,
        "itemNoun": args.item_noun,
        "itemNounPlural": args.item_noun_plural or args.item_noun + "s",
    }
    # These go into front matter and into text that check_app scans for unfilled tokens.
    for value in names.values():
        if re.search(r"[\r\n]|__[A-Z][A-Z0-9_]*__", value):
            sys.exit("names cannot hold a line break or a __TOKEN__, nothing was changed: %r" % value)
    add(target, names)


if __name__ == "__main__":
    main()
