#!/usr/bin/env python3
"""Confirm a target's app feature is complete: every recorded file is there and the app builds.

Usage: python3 check_app.py <target>
Exits 0 when complete, 1 with one line per problem otherwise.
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

RECORD = ".app-skill-creator.json"
START = "<!-- app-skill-creator:start -->"
END = "<!-- app-skill-creator:end -->"


def problems(target):
    record_path = target / RECORD
    if not record_path.is_file():
        return ["no %s record: the app feature has not been added" % RECORD]
    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
    except ValueError as err:
        return ["%s does not parse: %s" % (RECORD, err)]
    found = ["missing file: " + rel for rel in record.get("added", []) if not (target / rel).is_file()]
    if found:
        return found

    app_dir = target / record["app_dir"]
    if record["target_type"] == "single-skill":
        text = (target / "SKILL.md").read_text(encoding="utf-8")
        if text.count(START) != 1 or text.count(END) != 1:
            found.append("SKILL.md does not have exactly one app-skill-creator section")
        instructions = app_dir / "references" / "create-app.md"
    else:
        instructions = app_dir / "SKILL.md"
    left = sorted(set(re.findall(r"__[A-Z][A-Z0-9_]*__", instructions.read_text(encoding="utf-8"))))
    if left:
        found.append("%s still has unfilled tokens: %s" % (instructions.relative_to(target), ", ".join(left)))

    # The real test: the target's own build script builds its own config, with items and with none.
    with tempfile.TemporaryDirectory() as tmp:
        empty = pathlib.Path(tmp) / "empty.json"
        empty.write_text('{"items": []}', encoding="utf-8")
        for label, data in (("sample data", app_dir / "assets" / "app" / "sample-data.json"), ("zero items", empty)):
            run = subprocess.run(
                [sys.executable, str(app_dir / "scripts" / "build_app.py"),
                 "--config", str(app_dir / "assets" / "app" / "app.config.json"),
                 "--data", str(data), "--out", str(pathlib.Path(tmp) / "app.html")],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
            )
            if run.returncode != 0:
                found.append("build with %s failed: %s" % (label, run.stderr.strip()))
    return found


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        sys.exit(__doc__)
    found = problems(pathlib.Path(args[0]))
    for line in found:
        print(line)
    if found:
        sys.exit(1)
    print("App feature is complete in %s" % args[0])


if __name__ == "__main__":
    main()
