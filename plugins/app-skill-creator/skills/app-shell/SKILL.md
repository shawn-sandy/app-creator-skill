---
name: app-shell
description: Builds a lean, installable Claude app shell with made-up sample items and how-to steps inside the app, then publishes it. Use when asked for an app shell, a starter app or a new installable app.
---

# Build an app shell

Builds one installable app page with search, filter chips, item cards, made-up sample items and
a "How to use this app" panel, then publishes it so the person can install it and start building
from there. It is the lightest way in: no skill or plugin is needed, and nothing is written into
anyone's folders.

`<skill-dir>` below is the folder that holds this file. The build uses the creator's kit, so
`<kit-dir>` is `<skill-dir>/../add-app/assets/kit` and the build script is
`<skill-dir>/../add-app/scripts/build_app.py`.

## Why a plain page

Only a plain, hand-built artifact can be installed as an app. Artifacts made from a type
(Dashboard or Data, Docs, Slides, Sheets, Design, Whiteboard) never offer "Install as app". Publish
the built page itself; never create this app from an artifact type, even when a tool suggests one.

## 1. Settle the basics

From the request, work out:

- the app's name, short and plain (`Reading list`)
- the item, singular and plural, in lower case (`book`, `books`)
- up to three details each item shows (`author`, `status`, `added`)
- the one detail to filter by, if any has a small set of repeating values

If the request does not say what the app lists, ask one short question. Otherwise do not ask:
the person will change the shell later. "Just a shell" with no subject gets the starter files as
they are.

## 2. Write the two files

In a new folder named after the app (`reading-list-app/`), outside any skill folder:

- `app.config.json`: copy `<skill-dir>/assets/shell/app.config.json` and set `appName`,
  `itemNoun`, `itemNounPlural`, `fields`, `filterKey` and `emptyHint`.
- `sample-data.json`: copy `<skill-dir>/assets/shell/sample-data.json` and rewrite the five items
  in the app's own terms. Keep `"sample": true` on the file and on every item. Make every item up;
  never copy real people's data into the samples.

Keep `guide` in the config and rewrite its steps in the app's terms, four or five short sentences
written to the person using the app:

1. what the app lists, and that the current items are made-up samples
2. how to search, naming what the search covers
3. how the filter works, or leave this step out when there is no filter
4. how to bring in their own items: ask Claude to rebuild the app with their data
5. how to install it: open the artifact in Claude for Mac or Windows and choose Install as app

## 3. Build

```bash
python3 <skill-dir>/../add-app/scripts/build_app.py --config app.config.json --data sample-data.json --out app.html --template-dir <kit-dir>
```

A build that exits non-zero names what is wrong; fix the config or the data, not the kit.

## 4. Publish

- With an artifact tool, publish `app.html` as a new artifact titled with the app's name. If the
  publisher needs a complete HTML document, build again with `--standalone` and publish that.
- With no artifact tool, build with `--standalone` and give the person the HTML file.

## 5. Tell the person, then stop

In a few plain sentences:

- that the app holds made-up sample items and a how-to panel, and nothing of theirs
- how to install it: open the artifact in Claude for Mac or Windows and choose Install as app from
  its menu; if the option is missing, check the app version and, on Team or Enterprise plans,
  whether an owner has turned it on
- that the app is private until they share it, and that rebuilding to the same artifact updates
  an installed app

Offer one next step in a line: rebuild it with their own items, or run
`/app-skill-creator:add-app` to give a skill this app feature. Do nothing more until they answer.

## Rebuilding with real items

When asked, write a data file in the same shape. Set `"sample": false` or remove the `sample` key
at the file level and on every replacement item. Keep the config, drop the guide step about samples,
build again, and publish to the same artifact so their link and installed app stay the same. `<kit-dir>/app-data-shape.md` describes the shape.
