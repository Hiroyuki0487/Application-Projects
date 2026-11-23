# Application Projects

This repository collects applications in `DevProjects/`, grouped by their
primary IDE or language. Keep each application in its own folder under the
matching category:

- `DevProjects/Eclipse Projects/` — Java and JavaFX projects developed in Eclipse.
- `DevProjects/Gambass Projects/` — Gambas 3 projects.
- `DevProjects/Visual Basic/` — Visual Basic projects for Windows and Visual Studio.

## Git workflow

Use `main` for the stable collection and short-lived work branches for changes,
for example `work/weight-calculator-ui`. When an application is ready, tag its
version independently so releases remain identifiable:

- `weight-calculator-linux-v1.0.0`
- `weight-calculator-windows-v1.0.0`

Attach each platform's build output to its corresponding GitHub release. Keep
generated build files out of the source folders.
