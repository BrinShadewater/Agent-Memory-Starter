# Agent Memory Starter v0.5.1

**Keep the first backup, even on the second try.**

A Markdown vault, three skills and four hooks for starting the next session with a useful record of the last one. The vault ships without personal memories.

## In this release

- Keep separate settings backups when two installs happen in the same second.
- Preview all four hooks before installing and identify which registrations to remove when uninstalling.
- Copy the vault and project-memory skill with Python commands that stop if the destination already exists.

## Try it

Extract `Agent-Memory-Starter-v0.5.1.zip` and open a terminal inside `Agent-Memory-Starter`.
Run `python -X utf8 skills/project-memory/scripts/lint_frontmatter.py vault` and `python -X utf8 hooks/install-hooks.py`. The second command previews the hooks. Read [INSTALL.md](INSTALL.md) before applying changes.

## What the checks cover

[Release checks](https://github.com/BrinShadewater/Agent-Memory-Starter/actions/workflows/release-checks.yml) run on Windows and Linux with Python 3.10 and 3.12. The export scan, vault lint and a repeat hook installation run against a disposable home directory. The installer check verifies the original backup and counts the registrations.

The checks do not start Claude Code or exercise a live vault. The task-health hook uses Windows Task Scheduler and ships with no tasks selected.

[Full guide](README.md) · [Changelog](CHANGELOG.md) · [MIT licence](LICENSE)
