# Security Policy

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Report it privately instead:

1. Go to [Report a vulnerability](https://github.com/shawn-sandy/app-creator-skill/security/advisories/new).
2. Describe the problem, the steps to reproduce it, and what an attacker could do with it.
3. Include a suggested fix if you have one.

Only the maintainer can see the report. You will be credited in the fix unless you ask not to be.

## What counts

Problems in the plugin's own files are in scope, in particular:

- `scaffold_app.py` writing, overwriting or deleting a file outside the target folder, or
  changing a file the scaffold did not add
- `inspect_folder.py` reading outside the folder it is given
- a built app page running script that came from a person's items, or loading anything from
  the network

The app page holds a person's items in plain text by design, and anyone with its link can read
them. That is stated in the app's footer and in the create-app instructions, and is not a
vulnerability on its own.

## Supported versions

| Version | Supported |
| --- | --- |
| Latest release on `main` | Yes |
| Anything older | No |

## Security features on this repository

Enabled with [gh-secure](https://github.com/GitHubSecurityLab/gh-secure):

- Branch protection on `main`
- Private vulnerability reporting
- Secret scanning with push protection
- Dependabot alerts and security updates
- Code scanning with CodeQL
