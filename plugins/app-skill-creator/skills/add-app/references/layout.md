# The standard layout

Every app the kit builds has the same parts, top to bottom, in one phone-first column.

| Part | What it does |
| --- | --- |
| Title | The app's name, from `appName`. |
| Sample banner | Shown only when the page was built from sample data. |
| Search field | Narrows the list as the person types, looking through `searchKeys`. |
| Filter chips | One chip per value of `filterKey`, plus All. Hidden when there are fewer than two values. |
| Count | How many items are showing, announced to screen readers. |
| Item cards | Title, summary, the configured `fields`, a link, tags, and a Sample label on sample items. |
| No-match state | Shown when search and filter leave nothing. |
| How-to panel | Optional numbered steps from the config's `guide`, shown above the list. |
| No-items-yet state | Shown instead of the list when the data holds zero items, with `emptyHint`. |
| Footer | The build date, and the sentence that the items are built into the page. |

The page uses system fonts and loads nothing from the network. It follows the light or dark
setting of the device.

## Where the files land

In a plugin, everything goes in one new skill folder, `skills/create-app/`. In a single skill, the
same files go under the skill's own folders.

| File | Plugin target | Single-skill target |
| --- | --- | --- |
| Instructions for create-app | `skills/create-app/SKILL.md` | `references/create-app.md`, plus one marked section in `SKILL.md` |
| Page template | `skills/create-app/assets/app/app-template.html` | `assets/app/app-template.html` |
| App script | `skills/create-app/assets/app/app.js` | `assets/app/app.js` |
| Config | `skills/create-app/assets/app/app.config.json` | `assets/app/app.config.json` |
| Sample items | `skills/create-app/assets/app/sample-data.json` | `assets/app/sample-data.json` |
| Data shape | `skills/create-app/references/app-data-shape.md` | `references/app-data-shape.md` |
| Build script | `skills/create-app/scripts/build_app.py` | `scripts/build_app.py` |
| Record of what was added | `.app-skill-creator.json` | `.app-skill-creator.json` |
