---
name: add-app
description: Adds an app feature to an existing skill or plugin so each person who installs it can build their own installable app. Use when asked to add an app to a skill or plugin.
---

# Add an app to a skill or plugin

An installed Claude app cannot be handed to another person. A skill can. This workflow adds an app
feature to a skill or plugin (the target), so everyone who installs it can run its create-app
command and get their own app, built from their own items.

You are working in someone else's skill. Read `references/edit-rules.md` before writing anything.
`<skill-dir>` below is the folder that holds this file. The target is the folder the developer
named, or the current folder when they named none.

## 1. Read the target

```bash
python3 <skill-dir>/scripts/inspect_folder.py <target>
```

This prints a read-only summary: the target type, its skills, and the field names found in its
data files.

- `target_type` is `neither`: stop. Say the folder is not a skill or a plugin yet and that this
  version does not handle that.
- `has_app_feature` is `true`: stop. Say the app feature is already there, list what
  `<target>/.app-skill-creator.json` records, and change nothing. Updating an older kit is not
  supported yet.

## 2. Propose a shell, then wait

Follow `references/light-shell.md` to turn the summary into a proposal of a few lines: what the
app lists, which details each item shows, and one or two ways to search or filter. Say that the
developer can accept it, adjust it, or take the empty structure instead (the kit with its starter
config and nothing filled in).

**Write nothing before the developer confirms.** Do not run the scaffold, create a file, or edit
the target until they have accepted the proposal, adjusted it, or chosen the empty structure. If
nobody is there to answer, stop after the proposal.

## 3. Scaffold

```bash
python3 <skill-dir>/scripts/scaffold_app.py <target> --app-name "<app name>" --item-noun <noun> --item-noun-plural <plural>
```

For the empty structure, run it with no names. The script only adds files, refuses to overwrite
one, and records every path it added in `<target>/.app-skill-creator.json`.
`references/layout.md` says what lands where.

## 4. Fill in the shell

Skip this step for the empty structure. Otherwise, in the folder the scaffold reported:

- `assets/app/app.config.json`: set `fields`, `searchKeys`, `filterKey` and `emptyHint` to match
  the accepted proposal.
- `assets/app/sample-data.json`: replace the five starter items with five made-up items in the
  target's own terms. Keep `"sample": true` on the file and on every item. Never copy real
  people's data into the samples.
- `references/app-data-shape.md`: add a short section naming the target's own `fields` keys.
- The create-app instructions (`SKILL.md` in a plugin's `skills/create-app/`, or
  `references/create-app.md` in a single skill): step 1 has a marked note for the developer.
  Replace it only with what the developer tells you about where the target keeps a person's
  items. The creator never decides where a target keeps its data. If they have not said, leave
  the note and tell them it is theirs to fill in.

Do not edit `app-template.html`, `app.js` or `build_app.py` in the target.

## 5. Check, build, publish

```bash
python3 <skill-dir>/scripts/check_app.py <target>
python3 <app-dir>/scripts/build_app.py --config <app-dir>/assets/app/app.config.json --data <app-dir>/assets/app/sample-data.json --out app-preview.html
```

`<app-dir>` is `<target>/skills/create-app` for a plugin and `<target>` for a single skill. Write
`app-preview.html` outside the target. If check prints a problem, fix it and run it again.

Publish the preview as an artifact when an artifact tool is available. If the publisher needs a
complete HTML document, build again with `--standalone` and publish that. With no artifact tool,
build with `--standalone` and give the developer the file. This preview holds sample items only.

## 6. Tell the developer

- what was added, from the scaffold's output, and that nothing else changed
- that the preview shows made-up sample items, and a person's real app never does
- how to install the preview: open the artifact in the Claude desktop app and install it as an app
- what is theirs to do: say in the create-app instructions where a person's items come from
- how to undo it all: `python3 <skill-dir>/scripts/scaffold_app.py <target> --remove`
