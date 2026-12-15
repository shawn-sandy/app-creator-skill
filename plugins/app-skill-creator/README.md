# App Skill Creator

Adds an app feature to an existing skill or plugin. After that, anyone who installs the skill can
run its create-app command and get their own app: one page that lists their items, with search
and a filter, which they can install from the Claude desktop app.

Three names are used throughout. The creator is this plugin. The app skill is your skill once the
app feature is in it. The app is the page the app skill builds for each person.

## Using it

Run `/app-skill-creator:add-app` in the folder of a skill or plugin, or name the folder.

1. It reads the folder and proposes, in a few lines, what the app would list, what each item
   shows, and how to search or filter.
2. It waits. You accept the proposal, adjust it, or ask for the empty structure and fill it in
   yourself. Nothing is written before you answer.
3. It adds the app files, checks them, builds a preview from made-up sample items, and publishes
   the preview. The preview file is written outside your folder, or given to you as a file when no
   artifact tool is available.

## Starting with a shell

Run `/app-skill-creator:app-shell` to get a standalone app without touching any skill or plugin.
It writes a config and five made-up sample items into a new folder named after the app, builds
them with the kit, and publishes the page. The app shows a "How to use this app" panel (the
config's optional `guide`) that tells the person what the samples are, how to search and filter,
how to bring in their own items, and how to install it. Rebuild with real items later, or run
add-app to give a skill the same app feature.

## What add-app reads

`scripts/inspect_folder.py` prints a summary of the folder: whether it is a plugin or a single
skill, the names and descriptions of its skills, file counts by extension, and the field names
with one short example value from up to three JSON, CSV and front-matter Markdown files each. It
reads nothing outside the folder, skips any file over 200 KB, and writes nothing.

## What it writes into a target

A plugin (a `.claude-plugin/plugin.json` and a `skills/` folder) gets one new skill folder:

- `skills/create-app/SKILL.md`, the create-app command
- `skills/create-app/assets/app/`: `app-template.html`, `app.js`, `app.config.json`,
  `sample-data.json`
- `skills/create-app/references/app-data-shape.md`
- `skills/create-app/scripts/build_app.py`

A single skill (a `SKILL.md` at its root) gets the same files under its own `assets/app/`,
`references/` (with the instructions as `references/create-app.md`) and `scripts/`, plus one
section appended to `SKILL.md` between `<!-- app-skill-creator:start -->` and
`<!-- app-skill-creator:end -->`.

Both get a `.app-skill-creator.json` record at the top of the target listing every path added.

## What it never changes

- No file that was already in the target is edited, moved or deleted, apart from the one appended
  section in a single skill's `SKILL.md`.
- No file is overwritten. If a file it would add is already there, it stops and adds nothing.
- A second run on a target that has the record stops, lists what the record holds, and changes
  nothing.
- It does not decide where your skill keeps a person's items, how they are stored, or how they
  are shared. The create-app instructions carry a note for you to fill in.

## The app

One page, system fonts, no network requests. It holds a title, a search field, filter chips, item
cards, a no-match state, a no-items-yet state, and a footer with the build date. A person with no
saved items gets the no-items-yet state, never the sample items.

A person's items are built into the page. Anyone who has the link can read them, and both the
create-app instructions and the app's footer say so.

## Removing it

```bash
python3 <plugin folder>/skills/add-app/scripts/scaffold_app.py <target> --remove
```

This deletes exactly the files the record lists, including any edits you made to them, removes
the appended section, and deletes the record. It also deletes any `__pycache__` folder inside a
folder it created. A folder it created is removed only when it is then empty; one that holds files
you added afterwards is kept, with those files, and the command says so. Copy out a config or
sample file you want to keep before you run it.

## Limits

- The folder has to be a skill or a plugin already.
- Updating a target to a newer kit is not supported yet.
- An installed app picked up a rebuild published to the same artifact when this was tried once.
  How quickly it changes was not recorded. See `docs/findings.md` in the repository.
