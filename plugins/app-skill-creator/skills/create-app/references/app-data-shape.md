# App data shape

The app is built from two files: a config that says what the app is, and a data file that holds
the items. `scripts/build_app.py` reads both and writes one page.

Where the items come from is this skill's decision. The build only needs them written to one JSON
file in the shape below.

## Data file

A JSON object. `items` is required and may be an empty list.

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `sample` | boolean | no | `true` marks the whole file as made-up examples. The app shows a sample banner. |
| `items` | list | yes | The items the app lists. Empty is allowed: the app shows how to add the first one. |

## Item

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| `id` | string | yes | Unique within the file. |
| `title` | string | yes | The card heading. |
| `summary` | string | no | One or two lines under the title. |
| `fields` | object | no | Extra details. Only the keys named in the config's `fields` are shown. |
| `tags` | list of strings | no | Shown as pills, and the default source for the filter chips. |
| `url` | string | no | A link shown on the card. Only `http`, `https` and `mailto` links are rendered. |
| `sample` | boolean | no | `true` labels this one item as a sample. |

## Config (`assets/app/app.config.json`)

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `appName` | string | yes | The app's title. |
| `itemNoun` | string | yes | What one item is called, in lower case: `clip`, `recipe`. |
| `itemNounPlural` | string | no | Defaults to `itemNoun` plus `s`. |
| `fields` | list of `{key, label}` | no | Which keys of an item's `fields` appear on its card, and their labels. |
| `searchKeys` | list of strings | no | What search looks through. Item keys or `fields` keys. Defaults to title, summary and tags. |
| `filterKey` | string | no | What the filter chips are made from. An item key or a `fields` key. Defaults to `tags`. |
| `emptyHint` | string | no | One line on how to add the first item, shown when there are no items. |
| `guide` | object | no | How-to steps shown in a panel at the top of the app: `steps` (a non-empty list of strings) and an optional `title`. |

The build adds two keys of its own to the page, and neither belongs in the config file:
`dataSource` (`sample` or `saved`) and `generatedOn` (the build date).

## This app's fields

| Key | Meaning |
| --- | --- |
| `source` | Which file of the plugin the part comes from. Shown on the card as From. |

Each item carries one tag naming its group: `Workflow step`, `Layout part` or `Way to start`.
