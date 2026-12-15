# App Skill Creator

A Claude plugin marketplace with one plugin, `app-skill-creator`.

An installed Claude app cannot be handed to another person, but a skill can. The plugin adds an
app feature to a skill or plugin you already have, so everyone who installs your skill can run one
command and get their own installable app, built from their own items.

`app-skill-creator` is a working name and may change before a wider release.

## What the plugin holds

| Command | What it does |
| --- | --- |
| `/app-skill-creator:add-app` | Reads a skill or plugin, proposes what its app would show, waits for your answer, then adds the app files and a create-app command to it. |
| `/app-skill-creator:app-shell` | Builds a standalone starter app with made-up sample items and a how-to panel inside the app, then publishes it for you to install and build from. |
| `/app-skill-creator:create-app` | Builds the plugin's own app, a searchable guide to its workflow steps, layout parts and ways to start. The plugin made this by running add-app on itself. |

See [plugins/app-skill-creator/README.md](plugins/app-skill-creator/README.md) for what add-app
reads, writes and never changes.

## Install

In Claude Code:

```text
/plugin marketplace add shawn-sandy/app-creator-skill
/plugin install app-skill-creator@app-creator-skill
```

The scripts need `python3` (3.9 or later) and nothing else.

## Layout

- `.claude-plugin/marketplace.json` names the marketplace and lists its plugins.
- `plugins/app-skill-creator/` holds the plugin: its manifest and its three skills.
- `tests/` holds the tests and two made-up fixtures, a plugin and a single skill.
- `SECURITY.md` says how to report a security problem.
- `docs/findings.md` records what was observed about commands, Python and installed apps.
- `docs/plans/` and `docs/prototypes/` hold the implementation plan and its prototype.

## Tests

```bash
python3 -m unittest discover -s tests
```

```bash
npx -y -p typescript tsc --allowJs --checkJs --strict --noEmit --target es2020 --lib es2020,dom,dom.iterable plugins/app-skill-creator/skills/add-app/assets/kit/app.js
```

## License

MIT. See [LICENSE](LICENSE).
