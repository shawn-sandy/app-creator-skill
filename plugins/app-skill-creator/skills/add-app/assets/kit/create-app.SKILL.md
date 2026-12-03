---
name: create-app
description: Builds your own __APP_NAME__ app from your saved __ITEM_NOUN_PLURAL__ and publishes it as a page you can install. Use when asked to create, build, rebuild or update the app.
---

# Create your __APP_NAME__ app

Builds one page that lists the person's own __ITEM_NOUN_PLURAL__, with search and a filter, and
publishes it so they can install it as an app. An installed app cannot be handed to someone else,
so each person runs this themselves.

All paths below are inside `__APP_DIR__`.

## 1. Get the person's __ITEM_NOUN_PLURAL__

Write the person's __ITEM_NOUN_PLURAL__ to one JSON file in the shape described in
`references/app-data-shape.md`.

<!-- Developer: say here where __TARGET_NAME__ keeps a person's __ITEM_NOUN_PLURAL__ and how to
read them. The app kit does not decide this. -->

If the person has nothing saved yet, write `{"items": []}` and carry on. The app then shows how to
add the first __ITEM_NOUN__. Never build a person's app from `assets/app/sample-data.json`: those
items are made up and exist only so the developer can see the app.

## 2. Build the page

```bash
python3 __APP_DIR__/scripts/build_app.py --config __APP_DIR__/assets/app/app.config.json --data <data file> --out app.html
```

Use the template and script as they are. A build that exits non-zero names what is wrong; fix the
config or the data file, not the template.

## 3. Publish it

- If an artifact tool is available, publish `app.html` as an artifact titled "__APP_NAME__". When
  the person already has this app, publish to the same artifact so their link stays the same.
- If the publisher needs a complete HTML document, run the build again with `--standalone` and
  publish that file instead.
- With no artifact tool at all, build with `--standalone` and give them the HTML file.

## 4. Tell the person

Say this every time, in a few plain sentences:

- how many __ITEM_NOUN_PLURAL__ are in the app, and the date it was built
- how to install it: open the artifact in the Claude desktop app and choose to install it as an app
- that their __ITEM_NOUN_PLURAL__ are built into the page, so anyone who has the link can read
  them, and the link should go only to people who should see them
- that the app shows what was saved when it was built, and running this again rebuilds it
