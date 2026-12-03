#!/usr/bin/env python3
"""Print a read-only JSON summary of a folder, for proposing what its app could show.

Usage: python3 inspect_folder.py <folder>

Reports the target type, the skills found, file counts by extension, and for up to three JSON,
CSV and front-matter Markdown files each: the field names with one short example value.
Reads nothing outside the folder and nothing over 200 KB. Writes nothing.
"""
import csv
import io
import json
import os
import pathlib
import sys

MAX_BYTES = 200 * 1024
PER_EXTENSION = 3
EXAMPLE_CHARS = 80
SKIP_DIRS = {".git", "node_modules", "__pycache__"}
SAMPLED = (".json", ".csv", ".md")


def short(value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return text if len(text) <= EXAMPLE_CHARS else text[: EXAMPLE_CHARS - 1] + "…"


def front_matter(text):
    """Top-level `key: value` lines of a leading --- block.

    ponytail: line-based, not a YAML parser; nested and multi-line values come out as raw text.
    Swap in a real parser only if proposals start depending on those values.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if line[:1] not in (" ", "\t", "#", "") and ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip().strip("\"'")
    return {}


def fields_of(path, text):
    """{field name: example value} for one file, or None when it has no fields."""
    if path.suffix == ".json":
        try:
            value = json.loads(text)
        except (ValueError, RecursionError):
            return None
        if isinstance(value, list):
            value = next((entry for entry in value if isinstance(entry, dict)), None)
        if not isinstance(value, dict):
            return None
        return {str(key): short(entry) for key, entry in value.items()}
    if path.suffix == ".csv":
        try:
            rows = list(csv.reader(io.StringIO(text)))[:2]
        except csv.Error:
            return None
        if not rows:
            return None
        example = rows[1] if len(rows) > 1 else []
        return {name: short(example[i]) if i < len(example) else "" for i, name in enumerate(rows[0])}
    fields = front_matter(text)
    return {key: short(value) for key, value in fields.items()} or None


def inside(path, root):
    resolved = path.resolve()
    return resolved == root or root in resolved.parents


def read_capped(path, root):
    """The file's text, or None when it is outside the folder, too big or not text."""
    try:
        # is_file: a pipe or device named like a data file would block the read.
        if not inside(path, root) or not path.is_file() or path.stat().st_size > MAX_BYTES:
            return None
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def skill_at(path, root):
    text = read_capped(path, root)
    fields = front_matter(text) if text else {}
    return {"name": fields.get("name", path.parent.name), "description": fields.get("description", "")}


def summarise(folder):
    root = pathlib.Path(folder).resolve()
    if (root / ".claude-plugin" / "plugin.json").is_file() and (root / "skills").is_dir():
        kind = "plugin"
        skills = [skill_at(p, root) for p in sorted((root / "skills").glob("*/SKILL.md"))]
    elif (root / "SKILL.md").is_file():
        kind = "single-skill"
        skills = [skill_at(root / "SKILL.md", root)]
    else:
        kind, skills = "neither", []

    counts, samples, skipped = {}, {ext: [] for ext in SAMPLED}, []
    # followlinks=False keeps the walk inside the folder; inside() catches linked files.
    for current, dirs, files in os.walk(str(root), followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not (pathlib.Path(current) / d).is_symlink())
        for name in sorted(files):
            path = pathlib.Path(current) / name
            rel = path.relative_to(root).as_posix()
            if not inside(path, root):
                skipped.append({"path": rel, "reason": "points outside the folder"})
                continue
            ext = path.suffix.lower() or "(none)"
            counts[ext] = counts.get(ext, 0) + 1
            if ext not in samples or len(samples[ext]) >= PER_EXTENSION:
                continue
            text = read_capped(path, root)
            if text is None:
                skipped.append({"path": rel, "reason": "over 200 KB or not text"})
                continue
            fields = fields_of(path, text)
            if fields:
                samples[ext].append({"path": rel, "fields": fields})
    return {
        "folder": str(root),
        "target_type": kind,
        "has_app_feature": (root / ".app-skill-creator.json").is_file(),
        "skills": skills,
        "file_counts": dict(sorted(counts.items())),
        "samples": {ext: found for ext, found in samples.items() if found},
        "skipped": skipped,
    }


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1 or not pathlib.Path(args[0]).is_dir():
        sys.exit(__doc__)
    print(json.dumps(summarise(args[0]), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
