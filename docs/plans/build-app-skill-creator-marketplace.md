---
status: in-progress
type: feature
created: 2026-12-03
repo: app-creator-skill
effort: high
workflow: never
artifact-url: https://claude.ai/artifact/1hY3pZR77qCPtDZD3Us7gZ
prototype: docs/prototypes/add-app-items.html
proto-model: {"entity":"App item","fields":[{"name":"title","type":"string"},{"name":"summary","type":"string"},{"name":"group","type":"string"},{"name":"sample","type":"bool"}],"action":"Add item","successSignal":"items in the app"}
glance: An installed Claude app cannot be handed to another person, so today every skill author who wants their users to have an app has to hand-build the generator themselves. This plan ships that generator once, as an installable plugin, and we will know it worked when the plugin adds an app feature to itself and its own app installs on a Mac.
---

# Plan: Ship App Skill Creator as its own plugin marketplace, proven by building its own app

## Objective

Stand up a new plugin marketplace repository whose one plugin, `app-skill-creator`, adds an app feature to an existing skill or plugin, so that anyone who installs that skill can run one command and get their own installable app. The plan is done when the plugin has added that feature to itself and the resulting app is installed.

## Context

Claude can publish a page as an artifact (a hosted page) and the desktop app can install it as an app, but an installed app cannot be passed to someone else. Each person has to generate the app themselves. A skill can be shared, so the skill is the thing that has to carry the app. The Hello Neighbor provider skill already proved the pattern by hand: a fixed page template, a type-checked script, a Python build script that fills the template with a config and a data file, and instructions that publish the result. This plan turns that hand-built pattern into a tool.

The product is a framework, not a set of ready-made apps. It adds the app files and the workflow to a target and stops there. Where a target skill keeps its data, how it stores it, and how it is shared all stay with that skill's developer.

Three layers are in play, and the plan uses these names throughout. The creator is this plugin, run by a developer in a folder. The app skill is the developer's skill once the app feature is in it. The app is the artifact the app skill builds for each person who runs it.

The repository layout copies the one Gleaner uses (`shawn-sandy/gleaner`): `.claude-plugin/marketplace.json` at the top, and each plugin under `plugins/<name>/` with its own `.claude-plugin/plugin.json`. Nothing else from Gleaner's repository is copied. The owner asked for none of its validation script, lint, workflows, release automation, or ChatGPT metadata in this first version.

Known risks. The creator edits someone else's skill, so it only ever adds files, records what it added, and can remove them. The suggested shell can guess wrong, so it always shows its proposal and waits. Two things are not yet known and could change later steps, so phase one answers them before anything is built: whether an installed app picks up a rebuild, and whether a new skill folder inside a plugin is picked up as its own command. Installing an app needs a person at a Mac with the Claude desktop app, so steps 1 and 13 cannot be finished by an agent alone.

The plugin name `app-skill-creator` is a working name. It appears in the plugin folder and every command, and the marketplace is named `app-creator-skill` after the repository, so no install instructions are published until the final name is chosen.

## Decisions

- The marketplace is the repository `shawn-sandy/app-creator-skill`, and the marketplace takes the repository's name, `app-creator-skill` — Gleaner names its marketplace after its repository the same way. The plugin keeps the working name `app-skill-creator`, which the owner chose; the two names differ only in word order, so the rename follow-up should settle both at once.
- No repository tooling beyond what the plugin itself needs: no validation script, markdown lint, GitHub workflows, release automation, or ChatGPT metadata — the owner chose none of Gleaner's setup for the first version.
- Tests use only what ships with Python and Node: `python3 -m unittest` for the scripts and a one-off `npx` TypeScript check for the app script — this gives a runnable completion check without adding a package.json or any installed dependency.
- The app script stays plain JavaScript with JSDoc types under `// @ts-check`, checked in strict mode — the Hello Neighbor demo already works this way, it satisfies the owner's rule that JavaScript be type-safe, and it needs no compile step in a target skill.
- The four scripts are Python, starting from the demo's `build_app.py` — the demo proved Python is available where the skill runs, and step 2 confirms it before the scripts are written.
- For a plugin target the app feature is one new skill folder, `skills/create-app/`, and no existing file is edited; for a single-skill target the files go under that skill and one marked section is appended to its SKILL.md — a plugin can take a new skill without touching the others, a single skill cannot.
- The suggested light shell is the default way to start and the empty structure is the fallback; the interview start is left out — the owner chose the light shell as the first one to build.
- A person with no saved items gets an app with an empty state and one line on how to add the first item, never the sample items — made-up content must not appear in a real person's app; sample data is only for the developer's first shell.
- The template uses system fonts only and drops the demo's Google fonts link — the installed app then makes no network request and works offline.
- Running add-app on a target that already has the app feature stops, reports what the record lists, and changes nothing — updating an older kit is a later feature, and a second run must never overwrite a developer's edits.
- create-app states plainly, every time it builds, that the person's items are inside the page and that the link should go only to people who should see them, and the app's footer says the same — a published page is one share away from anyone, and the owner chose a plain statement over a confirmation prompt.
- The single-skill path appends one marked section to SKILL.md, as confirmed in review — it can be removed cleanly and nothing else in the file changes.
- The plan is not red-green-verify (tests written and seen failing before the code) — the repository is new and has no test runner, and the owner declined extra setup; tests are still written alongside each script.
- The plan is one sequential chain with phases, not parallel lanes — the scaffold script copies the kit, the skill instructions call the scripts, and the self-build runs the skill, so each phase needs the one before it.

## Files

- .claude-plugin/marketplace.json (new) — names the marketplace and lists the one plugin
- LICENSE (new) — MIT, matching Gleaner
- README.md (new) — a short status note from step 3, rewritten in step 14 with what the marketplace holds and how to add it
- docs/findings.md (new) — dated answers to the two open questions from phase one
- plugins/app-skill-creator/.claude-plugin/plugin.json (new) — plugin name, version, description, author
- plugins/app-skill-creator/README.md (new) — what the plugin reads, writes and adds to a target
- plugins/app-skill-creator/skills/add-app/SKILL.md (new) — the creator's workflow: read, propose, confirm, scaffold, build, publish
- plugins/app-skill-creator/skills/add-app/assets/kit/app-template.html (new) — the generic one-page app template
- plugins/app-skill-creator/skills/add-app/assets/kit/app.js (new) — the generic app script, JSDoc-typed
- plugins/app-skill-creator/skills/add-app/assets/kit/app.config.json (new) — starter config: app name, item noun, fields, search and filter keys
- plugins/app-skill-creator/skills/add-app/assets/kit/sample-data.json (new) — made-up items, marked as sample
- plugins/app-skill-creator/skills/add-app/assets/kit/create-app.SKILL.md (new) — template for the instructions a target's create-app command follows
- plugins/app-skill-creator/skills/add-app/assets/kit/app-data-shape.md (new) — template describing what each item looks like
- plugins/app-skill-creator/skills/add-app/references/layout.md (new) — the standard layout in words
- plugins/app-skill-creator/skills/add-app/references/light-shell.md (new) — how to read a folder and propose a shell
- plugins/app-skill-creator/skills/add-app/references/edit-rules.md (new) — what the creator may and may not change in a target
- plugins/app-skill-creator/skills/add-app/scripts/build_app.py (new) — fills the template and writes one self-contained page
- plugins/app-skill-creator/skills/add-app/scripts/scaffold_app.py (new) — copies the kit into a target, records what it added, can remove it
- plugins/app-skill-creator/skills/add-app/scripts/inspect_folder.py (new) — read-only summary of what a folder holds
- plugins/app-skill-creator/skills/add-app/scripts/check_app.py (new) — confirms a target's app feature is complete
- plugins/app-skill-creator/skills/create-app/SKILL.md (generated) — the creator's own create-app command, written by add-app in step 12
- plugins/app-skill-creator/skills/create-app/assets/app/data.json (new) — the creator's own content: its steps, layout parts and ways to start
- tests/test_build_app.py (new) — build script tests
- tests/test_scaffold_app.py (new) — scaffold, removal and check tests
- tests/test_inspect_folder.py (new) — folder summary tests
- tests/test_end_to_end.py (new) — scaffold a fixture, build it, check the page
- tests/fixtures/plugin/ (new) — a small made-up plugin with two skills
- tests/fixtures/single-skill/ (new) — a small made-up single skill

## Steps

### Phase: Confirm

1. [x] Run the installed Hello Neighbor provider skill to build its demo app, publish it as an artifact, install it from the Claude desktop app on a Mac, change one visible word in the output, publish again to the same artifact, and write what happened into docs/findings.md under the headings "Does an installed app pick up a rebuild" and "What the publish step needed for install to be offered". Why: the dogfooding loop and the wording of every create-app command depend on these two answers, and guessing them would bake a wrong instruction into every app skill Verify: docs/findings.md has both headings, each with a dated observation and a one-line consequence for the plan; this step needs a person at a Mac.
2. [x] Copy the Gleaner plugin folder to a scratch directory outside any repository, add an empty `skills/create-app/SKILL.md` with only a name and description, add that scratch copy as a local marketplace in Claude Code, and record in docs/findings.md whether `/gleaner:create-app` resolves and which `python3 --version` the session reports. Why: the plugin path assumes a new skill folder becomes its own command, and all four scripts assume Python is present where an app skill runs Verify: docs/findings.md gains the headings "Is a new skill folder its own command" and "Python where skills run", each with the command run and its output; if either answer is no, stop and revise steps 7 to 10 before continuing.

### Phase: Marketplace

3. [x] In the existing repository `shawn-sandy/app-creator-skill` add `.claude-plugin/marketplace.json` (name `app-creator-skill`, owner Shawn Sandy, one plugin entry with source `./plugins/app-skill-creator`), `plugins/app-skill-creator/.claude-plugin/plugin.json` (name, displayName, version `0.1.0`, description, author, repository, license), an MIT `LICENSE`, and a short status `README.md` with no install instructions. Why: these three files are what make a repository a marketplace that Claude Code can add and install from, and nothing else can be tested until they exist Verify: `python3 -c "import json;json.load(open('.claude-plugin/marketplace.json'));json.load(open('plugins/app-skill-creator/.claude-plugin/plugin.json'))"` exits 0, then the loop from the Claude Code marketplace guide passes: `claude plugin validate .` and `claude plugin validate ./plugins/app-skill-creator` both end in `Validation passed`, `claude plugin marketplace add ./` adds `app-creator-skill`, `claude plugin install app-skill-creator@app-creator-skill` succeeds, and `claude plugin list` shows it enabled; done on 2026-12-03 with Claude Code 2.1.335, where `claude plugin details app-skill-creator` reported zero skills, as expected before step 10.

### Phase: Kit

4. [x] Write `assets/kit/app-template.html` by generalising the demo's template: keep its colour tokens and both dark-mode guards, replace the Hello Neighbor header, tabs and forms with a title, a sample-data banner, a search field, tag filter chips, a list of item cards, a no-match state, a separate no-items-yet state, and a footer showing the build date and the sentence that the items are built into the page, use system fonts only with no font link, use the muted colour for the search field border, and expose the placeholders `__TITLE__`, `__APP_NAME__`, `__GENERATED_ON__`, `__CONFIG_JSON__`, `__DATA_JSON__` and `__APP_JS__`. Why: a fixed template is what makes every generated app look and behave the same, and the demo's field border measures 1.36:1 against its background, below the 3:1 the web accessibility guidelines require Verify: `grep -ci "hello neighbor\|provider" plugins/app-skill-creator/skills/add-app/assets/kit/app-template.html` prints 0, `grep -c "fonts.googleapis"` on the same file prints 0, and all six placeholders are present.
5. [x] Write `assets/kit/app.js` under `// @ts-check` with JSDoc types for `Item` (id, title, summary, fields, tags, url, sample), `Config` (appName, itemNoun, fields, searchKeys, filterKey, dataSource, generatedOn) and `Data`, rendering the list, search, tag filter, the no-match state, the no-items-yet state (shown when the data holds zero items, with the config's one line on how to add the first item) and sample labels from the two embedded JSON blocks, with every `localStorage` read and write wrapped in try/catch. Why: one generic, type-checked script means a target skill changes its config and data and never has to edit code to get a working app Verify: `npx -y -p typescript tsc --allowJs --checkJs --strict --noEmit --target es2020 --lib es2020,dom,dom.iterable plugins/app-skill-creator/skills/add-app/assets/kit/app.js` exits 0.
6. [x] Write the kit's starter content: `app.config.json`, `sample-data.json` with five made-up items each carrying `"sample": true`, `app-data-shape.md` describing every item field and config key in a table, and `create-app.SKILL.md` with the steps a target's command follows (get the data, run the build script, publish as an artifact, say how to install, state every time that the person's items are inside the page and the link should go only to people who should see them, and build with zero items when the person has none, never with the sample items). Why: these four files are what the scaffold copies and then fills in, so they have to be complete before the scaffold exists Verify: both JSON files parse, every key in `app.config.json` and every item field in `sample-data.json` has a row in `app-data-shape.md`, and `create-app.SKILL.md` contains the placeholder tokens the scaffold replaces.
7. [x] Write `scripts/build_app.py` from the demo's script with the Hello Neighbor filtering removed: read `--config` and `--data`, fail with a named message on a missing required key, accept a data file with zero items, embed both as JSON that is safe inside a script element, fill the six placeholders, support `--standalone`, and exit non-zero if any `__NAME__` placeholder remains in the output; cover it in `tests/test_build_app.py`. Why: this is the one script every app skill runs, so a silent bad build would reach every person who installs one Verify: `python3 -m unittest tests.test_build_app` exits 0 and `python3 plugins/app-skill-creator/skills/add-app/scripts/build_app.py --config plugins/app-skill-creator/skills/add-app/assets/kit/app.config.json --data plugins/app-skill-creator/skills/add-app/assets/kit/sample-data.json --out /tmp/kit.html --standalone` writes a page with no `__` placeholder left.

### Phase: Creator

8. [x] Write `scripts/scaffold_app.py` and `scripts/check_app.py` with fixtures under `tests/fixtures/`: detect a plugin target (a `.claude-plugin/plugin.json` with a `skills/` folder) and write everything into `skills/create-app/`, detect a single-skill target (a `SKILL.md` at its root) and write under its `assets/app/`, `references/` and `scripts/` plus one section appended to SKILL.md between `<!-- app-skill-creator:start -->` and `<!-- app-skill-creator:end -->` markers, refuse to overwrite any existing file, stop with a report of the recorded paths and change nothing when the target already has a `.app-skill-creator.json` record, write a `.app-skill-creator.json` record of every added path and the kit version, and support `--remove` to undo exactly what the record lists; cover both in `tests/test_scaffold_app.py`. Why: the creator works on someone else's skill, so adding only, recording, and being able to undo are what make it safe to run Verify: `python3 -m unittest tests.test_scaffold_app` exits 0, including a test that scaffolds a copy of each fixture, asserts no pre-existing file changed except the one marked SKILL.md section, runs `--remove`, and asserts the copy is byte-identical to the original.
9. [x] Write `scripts/inspect_folder.py` to print a read-only JSON summary of a folder: the target type, the skill names and descriptions found, file counts by extension, and for up to three JSON, CSV or front-matter Markdown files per extension the field names and one truncated example value each, never following a path outside the folder and capping any file read at 200 KB; cover it in `tests/test_inspect_folder.py`. Why: the suggested shell needs facts about what the folder holds, and gathering them in a script keeps the proposal grounded and keeps the read bounded Verify: `python3 -m unittest tests.test_inspect_folder` exits 0 and running it on `tests/fixtures/plugin` prints valid JSON naming both fixture skills.
10. [x] Write `skills/add-app/SKILL.md` with `references/layout.md`, `references/light-shell.md` and `references/edit-rules.md`: the workflow runs inspect, then proposes in a few lines what the app would display (the list, the details on each item, one or two ways to search or filter), then waits for the developer to accept, adjust or choose the empty structure, then scaffolds, fills in the config, data shape and sample data, runs check, builds, publishes the page as an artifact and says how to install it; state that the creator never decides where a target keeps its data. Why: the instructions are the product, and the wait before writing is the only thing standing between a wrong guess and files in someone's skill Verify: the SKILL.md description is at most 200 characters, every file it names exists, and it contains an explicit instruction to write nothing before the developer confirms.
11. [x] Install the plugin from the local marketplace in a fresh Claude Code session, run `/app-skill-creator:add-app` on a scratch copy of `tests/fixtures/plugin` and then on a scratch copy of `tests/fixtures/single-skill`, accepting the proposal the first time and choosing the empty structure the second, and write `tests/test_end_to_end.py` to scaffold a fixture, build it and assert on the page. Why: the scripts passing alone does not prove the instructions drive them correctly, and this is the first time the whole path runs Verify: in each scratch copy `git status --porcelain` lists only added paths plus the one modified SKILL.md for the single skill, `check_app.py` exits 0 on both, and `python3 -m unittest tests.test_end_to_end` exits 0.

### Phase: Self-build

12. [x] Run `/app-skill-creator:add-app` on `plugins/app-skill-creator` itself, accept a shell whose items are the creator's own parts, and write `skills/create-app/assets/app/data.json` from the creator's references: one item per workflow step, per layout part and per way to start, each with a title, a summary and a tag naming its group. Why: building the creator's own app first keeps the creator general and exercises every part of the flow before any outside skill is touched Verify: `python3 plugins/app-skill-creator/skills/add-app/scripts/check_app.py plugins/app-skill-creator` exits 0 and `git status --porcelain` shows only paths under `plugins/app-skill-creator/skills/create-app/` and the `.app-skill-creator.json` record.
13. [x] Run `/app-skill-creator:create-app` in a fresh session, publish the page as an artifact, install it from the Claude desktop app on a Mac, open it at phone width from the shared link, then change one summary in `data.json`, run create-app again and check the installed app against the answer recorded in step 1. Why: this is the objective itself, and it is the same path every person who installs an app skill will follow Verify: the installed app lists the creator's steps, layout parts and ways to start, search and the tag filter both narrow the list, the footer shows today's build date, and the browser console shows no errors; this step needs a person at a Mac.
14. Rewrite the top-level `README.md` (what the marketplace holds, how to add it and install the plugin) and `plugins/app-skill-creator/README.md` (what add-app reads, what it writes into a target, what it never changes, how to remove it), then install the plugin from `shawn-sandy/app-creator-skill` in a fresh session. Why: the README is written last so it describes what was actually built, and installing from the real repository is the check that the marketplace works for someone other than its author Verify: `/plugin marketplace add shawn-sandy/app-creator-skill` followed by `/plugin install app-skill-creator@app-creator-skill` succeeds in a fresh session and both `/app-skill-creator:add-app` and `/app-skill-creator:create-app` resolve.

## Tests

Tier 1 — This plan changes application code
- Objective: a scaffolded skill builds a working app page. File: tests/test_end_to_end.py; Type: smoke; Asserts: scaffolding a copy of the fixture plugin and running its own build script writes one self-contained page that contains every fixture item title, the sample label, a build date, and no leftover placeholder; Run: python3 -m unittest tests.test_end_to_end
- Unit: the build script. File: tests/test_build_app.py; Targets: build_app.py; Key cases: valid config and data, missing required key exits non-zero with the key named, a data file with zero items builds a page, a value containing a closing script tag is escaped, --standalone wraps the page in a full document, a leftover placeholder exits non-zero
- Unit: scaffold, check and removal. File: tests/test_scaffold_app.py; Targets: scaffold_app.py, check_app.py; Key cases: plugin target writes only under skills/create-app, single-skill target appends one marked section, an existing file is never overwritten, a second run on a scaffolded target changes nothing and exits non-zero, the record lists every added path, --remove restores the original bytes, check fails when a kit file is missing
- Unit: folder summary. File: tests/test_inspect_folder.py; Targets: inspect_folder.py; Key cases: plugin and single-skill detection, a folder that is neither, a file over the size cap is skipped, a symlink pointing outside the folder is not followed

## Acceptance Criteria

- [x] `python3 -m unittest discover -s tests` exits 0
- [x] The strict TypeScript check on `plugins/app-skill-creator/skills/add-app/assets/kit/app.js` exits 0
- [x] `docs/findings.md` holds a dated answer under each of its four headings
- [ ] The plugin installs from `shawn-sandy/app-creator-skill` in a fresh session and `/app-skill-creator:add-app` resolves
- [x] Running add-app on a copy of `tests/fixtures/plugin` leaves every pre-existing file byte-identical
- [x] Running add-app on a copy of `tests/fixtures/single-skill` changes its SKILL.md only between the two `app-skill-creator` markers
- [x] add-app shows its proposal and writes nothing until the developer confirms
- [x] `scaffold_app.py --remove` returns a scaffolded fixture to its original bytes
- [x] `plugins/app-skill-creator/skills/create-app/` exists and `check_app.py plugins/app-skill-creator` exits 0
- [x] The creator's own app is installed on a Mac and shows its steps, layout parts and ways to start
- [x] The built page shows its build date, and labels sample items as sample
- [x] A build from a data file with zero items shows the no-items-yet state and no sample item
- [x] Running add-app a second time on the same target changes no file
- [x] The kit template makes no network request: it contains no `http` URL outside the embedded data
- [x] The create-app instructions and the app footer both say the items are built into the page
- [x] The repository contains no GitHub workflow, lint config, release script or package.json

## Completion Report

- Step 1 — done with one change: the two questions were answered with this plugin's own app instead of the Hello Neighbor demo. The owner installed it on a Mac and reported that a rebuild published to the same artifact showed up in the installed app. Which control installed it, and how quickly the change appeared, were not recorded.
- Step 2 — done with one change: Gleaner is already installed on this machine, so the check used a scratch copy of `tests/fixtures/plugin` loaded with `claude --plugin-dir` instead of a scratch copy of Gleaner added as a marketplace. `/recipe-box:create-app` resolved.
- Step 11 — done with one change: the plugin was loaded with `claude --plugin-dir` in fresh headless sessions instead of being installed from the local marketplace.
- Step 13 — done with two changes: create-app's steps were run in the building session, not a fresh one, and search, the tag filter, the footer date, the console and the 375 px width were checked in a browser on the built page, not reported from the installed app or a phone. The owner confirmed the install and the changed summary.
- Step 14 (install from `shawn-sandy/app-creator-skill` in a fresh session) — both READMEs are rewritten; the install is not run because the work is uncommitted on a branch and reaching the default branch needs the owner's approval to commit, push and merge.
- The plugin installs from `shawn-sandy/app-creator-skill` in a fresh session and `/app-skill-creator:add-app` resolves — left unchecked: blocked on merging to the default branch, as for step 14. `/app-skill-creator:add-app` does resolve from the working tree.

## Verification

Start from a machine that has never seen the plugin. In a fresh Claude Code session run `/plugin marketplace add shawn-sandy/app-creator-skill` and `/plugin install app-skill-creator@app-creator-skill`; both succeed. Run `/app-skill-creator:create-app`; it builds one page and publishes it as an artifact. Install that artifact from the Claude desktop app on a Mac. The installed app opens to a list of the creator's own steps, layout parts and ways to start; typing in the search field narrows the list, choosing a tag chip narrows it further, a search with no match shows the no-match state, and the footer shows today's date and says the items are built into the page. Open the same artifact link on a phone; the page fits the width with no sideways scroll.

Then prove the creator works on a skill that is not itself. Copy `tests/fixtures/plugin` to a scratch folder, run `git init` and commit, run `/app-skill-creator:add-app` there and accept the proposal. `git status --porcelain` lists only new paths under `skills/create-app/` and the `.app-skill-creator.json` record. Run `python3 plugins/app-skill-creator/skills/add-app/scripts/scaffold_app.py --remove <scratch folder>`; `git status --porcelain` prints nothing.

Last, in the repository run `python3 -m unittest discover -s tests` and the strict TypeScript check from step 5; both exit 0.

## Previews

- Light shell app: list with search, focused search field, no match, and no items yet (steps 4, 5)
  Tokens copied from the Hello Neighbor demo template, assets/app-template.html (`--bg`, `--surface`, `--line`, `--ink`, `--muted`, `--accent`, `--note-bg`, `--note-ink`); `--field` is new and reuses the muted value, because the demo's field border on `--line` measured 1.36:1. Contrast measured with the WCAG relative-luminance script, 16 pairs across both themes: lowest text pair 5.68:1 (light muted text on the page background), lowest UI pair 5.82:1 (light focus ring on the page background); every pair passes.
  ```html
  <!doctype html>
  <html lang="en">
  <head>
  <meta charset="utf-8">
  <title>Light shell app states</title>
  <style>
    :root { --bg:#f1f5f3; --surface:#ffffff; --line:#d5dfda; --field:#54645e; --ink:#14231f; --muted:#54645e; --accent:#0f6b5c; --note-bg:#fdf1cf; --note-ink:#5c4300; }
    @media (prefers-color-scheme: dark) {
      :root:not([data-theme="light"]) { --bg:#0f1614; --surface:#18221f; --line:#2b3a35; --field:#9bb0a8; --ink:#e6efeb; --muted:#9bb0a8; --accent:#63cdb6; --note-bg:#3d3210; --note-ink:#f4dc92; }
    }
    :root[data-theme="dark"] { --bg:#0f1614; --surface:#18221f; --line:#2b3a35; --field:#9bb0a8; --ink:#e6efeb; --muted:#9bb0a8; --accent:#63cdb6; --note-bg:#3d3210; --note-ink:#f4dc92; }
    body { margin:0; padding:12px; background:var(--bg); color:var(--ink); font:14px/1.45 system-ui, sans-serif; }
    .grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(210px, 1fr)); gap:14px; }
    h2 { margin:0 0 6px; font-size:12px; color:var(--muted); text-transform:uppercase; letter-spacing:.06em; }
    label { display:block; font-weight:500; margin-bottom:4px; }
    input { width:100%; box-sizing:border-box; font:inherit; min-height:44px; padding:6px 10px; border:1px solid var(--field); border-radius:6px; background:var(--surface); color:var(--ink); }
    input:focus-visible, input.is-focus { outline:2px solid var(--accent); outline-offset:2px; }
    .banner { background:var(--note-bg); color:var(--note-ink); border-radius:6px; padding:6px 10px; margin:0 0 8px; }
    .count { color:var(--muted); margin:8px 0 6px; }
    .card { background:var(--surface); border:1px solid var(--line); border-radius:6px; padding:10px; margin:0 0 8px; }
    .card h3 { margin:0 0 2px; font-size:14px; }
    .card p { margin:0; color:var(--muted); }
    .pill { display:inline-block; margin-top:6px; padding:1px 8px; border:1px solid currentColor; border-radius:999px; color:var(--accent); font-size:12px; }
    .empty { border:1px dashed var(--field); border-radius:6px; padding:10px; color:var(--muted); margin:8px 0 0; }
  </style>
  </head>
  <body>
  <div class="grid">
    <section><h2>Default</h2>
      <p class="banner">Sample data. These items are made-up examples.</p>
      <label for="q1">Search items</label>
      <input id="q1" type="search" autocomplete="off">
      <p class="count" id="c1" aria-live="polite">2 items</p>
      <div id="list">
        <article class="card"><h3>First example item</h3><p>A one-line summary of the item.</p><span class="pill">Sample</span></article>
        <article class="card"><h3>Second example item</h3><p>Another short summary.</p><span class="pill">Sample</span></article>
      </div>
      <p class="empty" id="e1" hidden>No items match. Try a shorter search.</p>
    </section>
    <section><h2>Search focused</h2>
      <label for="q2">Search items</label>
      <input id="q2" class="is-focus" type="search" value="first" autocomplete="off">
      <p class="count">1 item</p>
      <article class="card"><h3>First example item</h3><p>A one-line summary of the item.</p><span class="pill">Sample</span></article>
    </section>
    <section><h2>No match</h2>
      <label for="q3">Search items</label>
      <input id="q3" type="search" value="zzz" autocomplete="off">
      <p class="count">0 items</p>
      <p class="empty">No items match. Try a shorter search.</p>
    </section>
    <section><h2>No items yet</h2>
      <p class="empty">Nothing saved yet. Save your first item, then run create app again.</p>
      <p class="count">Built 3 Dec 2026. Your items are built into this page.</p>
    </section>
  </div>
  <script>
    // The Default search filters its two cards in memory.
    var q = document.getElementById('q1'), cards = document.querySelectorAll('#list .card');
    q.addEventListener('input', function () {
      var n = 0, t = q.value.toLowerCase();
      cards.forEach(function (c) { var hit = c.textContent.toLowerCase().indexOf(t) > -1; c.hidden = !hit; if (hit) n++; });
      document.getElementById('c1').textContent = n + (n === 1 ? ' item' : ' items');
      document.getElementById('e1').hidden = n > 0;
    });
  </script>
  </body>
  </html>
  ```

## Next Steps

- Add the app feature to Gleaner
  Gleaner first needs its own feature that saves clips as data on the person's computer. That is Gleaner work and is not part of this plan.
  ```text
  In the shawn-sandy/gleaner repository, with the app-skill-creator plugin installed, first confirm Gleaner can write a person's saved clips to a local JSON file; if it cannot, stop and plan that feature in Gleaner before continuing. Then run /app-skill-creator:add-app on plugins/gleaner and accept a shell that lists clips with search and a tag filter. Do not edit any existing Gleaner skill. Follow the repository's CLAUDE.md: add the new skill to the skills array in scripts/validate-skills.mjs and add an Unreleased changelog bullet to README.md. Before reporting done, run npm run validate and npm test and confirm both exit 0, and confirm git status lists only new paths under plugins/gleaner/skills/create-app plus the validator and README edits.
  ```
- Add the app feature to OnCue
  OnCue's app browses and uploads videos, so it needs an OnCue decision on where an upload sends a video before this starts.
  ```text
  In the shawn-sandy/oncue repository, with the app-skill-creator plugin installed, run /app-skill-creator:add-app on the OnCue plugin and accept a shell that lists a person's rendered videos by project. Leave upload out unless the repository already documents where an upload goes. Do not edit any existing OnCue skill. Before reporting done, run python3 <path to the app-skill-creator plugin>/skills/add-app/scripts/check_app.py on the OnCue plugin folder and confirm it exits 0, and confirm git status lists only new paths under the new create-app skill folder.
  ```
- Choose the final name and rename before going public
  The four picks are Skillyard, Skillwright, Skillfront and Skillshell. Domains and a trademark look are still open.
  ```text
  In the shawn-sandy/app-creator-skill repository, rename the plugin from app-skill-creator to <final name>: the repository name, the name in .claude-plugin/marketplace.json, the plugin folder under plugins/, the name in plugin.json, the marker comments and record file name used by scaffold_app.py, and every command and path in both READMEs and all SKILL.md files. Before reporting done, run grep -ri "app-skill-creator" . and confirm it prints nothing outside .git, then run python3 -m unittest discover -s tests and confirm it exits 0.
  ```
- Add the interview start
  A third way to start, beside the suggested shell and the empty structure: the creator asks a few questions and builds the shell from the answers.
- Support folders that are not a skill yet
  Still an open design question: where the new skill lives and how it uses the source folder without the developer building inside it.
- Add repository checks and releases (wish list)
  A validation script, a Validate workflow and automatic releases in the style of Gleaner's repository, left out of this version on purpose.

## Unresolved Questions

- What is the final name? The working name is used everywhere in this plan.
- Does an installed app pick up a rebuild on its own? Yes, reported by the owner on 2026-12-03 and recorded in docs/findings.md.
- Is a new skill folder inside a plugin picked up as its own command? Yes, observed on 2026-12-03 and recorded in docs/findings.md.

## Resources

- Create a marketplace, Claude Code docs (https://code.claude.com/docs/en/plugins/create-marketplace) — the required `name`, `owner` and `plugins` fields, the rule that an entry's name must match the plugin manifest's name, relative `source` paths written from the marketplace root, and the validate, add, install, list loop used to verify step 3 and step 14.

- Hello Neighbor provider skill (`hello-neighbor-provider-app`): SKILL.md, assets/app-template.html, assets/app.js, scripts/build_app.py, references/data-shape.md — the hand-built pattern this plan generalises, and the source of the colour tokens.
- shawn-sandy/gleaner: .claude-plugin/marketplace.json and plugins/gleaner/.claude-plugin/plugin.json — the marketplace layout this plan copies; CLAUDE.md — the repository rules the Gleaner follow-up must respect.
- App Skill Creator — First Draft (https://claude.ai/code/artifact/93c17060-921e-45a0-8a9a-dc55f9af1b62) — the finalized product decisions.
- App Skill Creator — Implementation Plan (https://claude.ai/artifact/Pfh15Cvy7vzgVK6J39YHpM) — the earlier phase outline this plan supersedes in detail.
