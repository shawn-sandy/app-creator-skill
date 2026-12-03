---
name: create-app
description: Builds the App Skill Creator app, a searchable guide to its steps, layout parts and ways to start, and publishes it as a page you can install. Use when asked to create or rebuild the app.
---

# Create your App Skill Creator app

Builds one page that lists this plugin's parts (its workflow steps, layout parts and ways to
start), with search and a filter, and
publishes it so they can install it as an app. An installed app cannot be handed to someone else,
so each person runs this themselves.

All paths below are inside `<skill-dir>`, which is the folder that holds this file.

## 1. Get the person's parts

This plugin's parts are the same for everyone and ship with it. Use `assets/app/data.json` as the
data file. There is nothing to gather from the person.

If the person has nothing saved yet, write `{"items": []}` and carry on. The app then shows how to
add the first part. Never build a person's app from `assets/app/sample-data.json`: those
items are made up and exist only so the developer can see the app.

## 2. Build the page

```bash
python3 <skill-dir>/scripts/build_app.py --config <skill-dir>/assets/app/app.config.json --data <data file> --out app.html
```

Use the template and script as they are. A build that exits non-zero names what is wrong; fix the
config or the data file, not the template.

## 3. Publish it

- If an artifact tool is available, publish `app.html` as an artifact titled "App Skill Creator". When
  the person already has this app, publish to the same artifact so their link stays the same.
- If the publisher needs a complete HTML document, run the build again with `--standalone` and
  publish that file instead.
- With no artifact tool at all, build with `--standalone` and give them the HTML file.

## 4. Tell the person

Say this every time, in a few plain sentences:

- how many parts are in the app, and the date it was built
- how to install it: open the artifact in the Claude desktop app and choose to install it as an app
- that their parts are built into the page, so anyone who has the link can read
  them, and the link should go only to people who should see them
- that the app shows what was saved when it was built, and running this again rebuilds it
