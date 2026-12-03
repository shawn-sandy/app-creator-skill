# App Skill Creator

A Claude plugin marketplace with one plugin, `app-skill-creator`. The plugin adds an app feature to an existing skill or plugin, so anyone who installs that skill can run one command and get their own installable app.

**Status: in development.** The marketplace and plugin manifests are in place. The plugin ships no skills yet, and its name is a working name. Install instructions will be added once it does something.

## Layout

- `.claude-plugin/marketplace.json` names the marketplace and lists its plugins.
- `plugins/app-skill-creator/` holds the plugin and its manifest.
- `docs/plans/build-app-skill-creator-marketplace.md` is the implementation plan.
- `docs/prototypes/` holds the prototype made from that plan.

## License

MIT. See [LICENSE](LICENSE).
