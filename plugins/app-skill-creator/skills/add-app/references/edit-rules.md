# What the creator may and may not change in a target

The target is someone else's skill. These rules hold on every run.

## May

- Add the files listed in `layout.md`, through `scaffold_app.py` only.
- In a single-skill target, append one section to `SKILL.md`, between
  `<!-- app-skill-creator:start -->` and `<!-- app-skill-creator:end -->`.
- After the scaffold, edit the files it added: the config, the sample items, the data shape, and
  the developer note in the create-app instructions.

## May not

- Write anything before the developer confirms the proposal.
- Edit, move or delete any file that was in the target before the scaffold ran, apart from that
  one appended section.
- Overwrite a file. If a file the kit would add is already there, the scaffold stops and adds
  nothing.
- Run a second time on a target that has a `.app-skill-creator.json` record. Report what the
  record lists and stop.
- Decide where the target keeps a person's data, how it is stored, or how it is shared. That is
  the developer's decision.
- Put real people's data in the sample items.
- Edit the copied `app-template.html`, `app.js` or `build_app.py`. They are the same in every app
  skill on purpose.

## Undo

`scaffold_app.py <target> --remove` deletes exactly the files the record lists, including any
edits made to them since, removes the appended section, and deletes the record. Files the
developer added afterwards are left alone. Say so before running it for a developer.
