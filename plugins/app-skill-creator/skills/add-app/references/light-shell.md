# Proposing a light shell

A light shell is a first guess at the app: what it lists, what each item shows, and how a person
narrows the list. It comes from the output of `inspect_folder.py` and from nothing else. Do not
open more of the target's files to build it.

## From summary to proposal

1. **Pick the item.** Look in `samples` for the file whose fields read like one saved thing: a
   title or name, a date, a category. That thing is the item. If no file fits, take the item from
   what the skills' descriptions say the skill saves or produces. If that is unclear too, say so
   and offer the empty structure.
2. **Name it.** `itemNoun` is the singular in lower case (`recipe`). `appName` is short and plain
   (`Recipe box`). Prefer the target's own words.
3. **Map the fields.** One field becomes the title, one the summary. Up to three more become
   `fields` shown on the card. Leave the rest out.
4. **Pick the search and the filter.** Search covers the title, the summary and the tags. The
   filter is the one field with a small set of repeating values (a course, a shelf, a status). If
   nothing repeats, propose search alone.

## What to show the developer

A few lines, no file paths, no JSON:

> **Recipe box** would list your recipes.
> Each recipe shows its title, a one-line summary, and its course and cooking time.
> You can search by title and filter by course.
>
> Accept this, tell me what to change, or ask for the empty structure and fill it in yourself.

Then stop and wait. The guess can be wrong, and the developer's answer is the only check on it.

## The empty structure

The fallback. The scaffold runs with no names, and the developer gets the kit's starter config
(`My app`, `item`) and starter samples to edit themselves.
