# Findings

Answers to the open questions from phase one of the plan. Each entry is dated and says what it
means for the plan.

## Does an installed app pick up a rebuild

**Yes (2026-12-03).** Observed with this plugin's own app rather than the Hello Neighbor demo. The
owner installed https://claude.ai/artifact/9wzqhwJCseFMDJaNK6bPAM from the Claude desktop app on
a Mac. One summary in `skills/create-app/assets/app/data.json` was then changed, the page was
rebuilt and published to the same artifact, and the owner reported that the installed app showed
the new summary. Not recorded: whether it changed while the app was open, after reopening it, or
after opening the artifact link.

Consequence for the plan: publishing a rebuild to the same artifact is enough to update an
installed app, so create-app keeps telling the session to publish to the person's existing
artifact. The instructions still do not say how quickly the installed app changes.

## What the publish step needed for install to be offered

**A complete HTML document and nothing else (2026-12-03).** The claude.ai artifact publisher
refuses content that does not begin as an HTML document, so the build's `--standalone` output was
published, as a private artifact with a title and an icon. The owner was able to install that
artifact from the Claude desktop app. Not recorded: which control the owner used to install it.

Consequence for the plan: the create-app instructions tell the session to publish the
`--standalone` build when the publisher needs a complete document, and need no other publish
setting.

## Is a new skill folder its own command

**Yes (2026-12-03, Claude Code 2.1.333).** The plan's step 2 used a scratch copy of Gleaner.
Gleaner is already installed on this machine, so a scratch copy of `tests/fixtures/plugin`
(plugin name `recipe-box`) was used instead to avoid a name clash. After add-app created
`skills/create-app/` in it, this ran in a fresh headless session:

```text
claude -p "/recipe-box:create-app" --plugin-dir <scratch copy>
```

The session followed the new skill: it built the Recipe box app from the two fixture recipes and
reported "I built your Recipe box app with 2 recipes". `/app-skill-creator:add-app` resolved the
same way with `--plugin-dir plugins/app-skill-creator`.

Consequence for the plan: the plugin path stands. A plugin target gets one new skill folder and
no existing file is edited.

## Python where skills run

**Present (2026-12-03).** `python3 --version` printed `Python 3.9.6` in the session, and the
headless sessions ran `inspect_folder.py`, `scaffold_app.py`, `check_app.py` and `build_app.py`
with it.

Consequence for the plan: the four scripts stay Python and use only the standard library. They
are written for Python 3.9, so they avoid newer syntax.
