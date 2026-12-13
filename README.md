# 🗂️ Agent Memory Starter

![Licence](https://img.shields.io/badge/licence-MIT-blue?style=flat-square) ![Python](https://img.shields.io/badge/CI%20Python-3.10%20%7C%203.11%20%7C%203.12-3776ab?style=flat-square) ![Claude Skill](https://img.shields.io/badge/Claude-skill-d97757?style=flat-square) ![Shadewater Labs](https://img.shields.io/badge/Shadewater%20Labs-%E2%9A%97%EF%B8%8F-6b4fa2?style=flat-square) [![Release](https://img.shields.io/github/v/release/BrinShadewater/Agent-Memory-Starter?style=flat-square)](https://github.com/BrinShadewater/Agent-Memory-Starter/releases/latest)

[Release notes](RELEASE.md) · [Changelog](CHANGELOG.md)

A markdown memory vault, four hooks, three skills, and the operating discipline that
makes them work. For Claude Code, though most of it is portable to any agent that reads files.

**It ships empty.** No memories, no personal data, no project names. The structure and
the rules are the product; the contents become yours as you use it.

## 🧪 A perfectly valid note can be wrong

Yesterday's note says “Use port 8000.” The [linter](skills/project-memory/scripts/lint_frontmatter.py)
says `OK`. Today's `port.txt` says `8123`. The linter checked the frontmatter.
It never looked at the port.

Writing down `8123` buys you until the next restart. Keep the instruction instead.
**Before connecting, read `port.txt`.**

> The [v0.5.1](https://github.com/BrinShadewater/Agent-Memory-Starter/releases/tag/v0.5.1) ZIP includes the linter and hooks. Copy `try_kit.py` from the walkthrough below. You won’t find that example script in the ZIP.

<details>
<summary>Try the stale note, preview the hooks and restore a settings backup</summary>

Extract the [release ZIP](https://github.com/BrinShadewater/Agent-Memory-Starter/releases/latest).
Save this as `try_kit.py` beside `INSTALL.md` and run `python -X utf8 try_kit.py` from
that folder. The example gives the installer a temporary home with made-up settings.
Leave the `--apply` line inside the example.

```python
import os, subprocess, sys, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp).resolve()
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))

    def run(*args):
        subprocess.run([sys.executable, "-X", "utf8", *args], env=env, check=True)

    note, port = home / "note.md", home / "port.txt"
    port.write_text("8123")
    header = """---
title: Local server
created: 2024-01-01
updated: 2024-01-01
privacy: private
applies_when: Before connecting
verify: Read port.txt
---
"""
    lint = "skills/project-memory/scripts/lint_frontmatter.py"
    note.write_text(header + "Use port 8000.")
    run(lint, note)
    print(note.read_text().splitlines()[-1], "Current port:", port.read_text())
    revised = header.replace("updated: 2024-01-01", "updated: 2024-01-02")
    note.write_text(revised + "Read port.txt before connecting.")
    run(lint, note)

    settings = home / ".claude" / "settings.json"
    settings.parent.mkdir()
    original = b'{"demo": true}'
    settings.write_bytes(original)
    installer = "hooks/install-hooks.py"
    run(installer)
    assert settings.read_bytes() == original and not (settings.parent / "hooks").exists()
    run(installer, "--apply")
    assert settings.read_bytes() != original
    backup, = settings.parent.glob("settings.json.pre-kit-*")
    settings.write_bytes(backup.read_bytes())
    assert settings.read_bytes() == original
    print("Original settings restored.")
```

Look for two `OK` lines, `Dry run only`, then `Original settings restored.`
Restoring settings undoes registration. The copied scripts disappear when Python
cleans up the temporary home. No note goes in the shipped vault.

</details>

## 🎯 What problem this solves

Agents forget between sessions. The usual fix is a memory store, and the usual outcome is
a memory store full of things that are wrong. This kit is mostly about the second problem.

Three ideas do most of the work:

1. **Volatile facts belong in a hook that recomputes them, not a note someone has to
   remember to update.** Live state written into a note rots, and a stale fact that looks
   authoritative is worse than no fact, because an agent will act on it.
2. **Notes state their own trigger, not their topic.** A note organised by topic has to
   be remembered before it can help. `applies_when:` announces itself.
3. **Capture the fix, never the failure.** "X is broken" written into memory becomes a
   refusal cited back months after X was fixed.

Everything else is detail hanging off those three.

## 📦 What's in it

```
vault/         The memory structure. Ships empty, with the schema and policies filled in.
hooks/         Four hooks + an installer with proper installer discipline.
skills/        project-memory  - orient, write, close out (+ 3 validated scripts)
               skill-maintenance - audit, patch and repackage a skill library (+ 4 tools)
               site-scaffold   - stand up a new site on one consistent stack
craft/         Skill and procedure authoring craft. Independent of the memory system.
tools/         Pointers to two adjacent tools, and why they are not bundled.
```

**Read [`MANIFEST.md`](MANIFEST.md)** for what each file is and — more usefully — what was
deliberately left out and why.

### 🪝 The hooks, which are the fastest win

| Hook | Event | What it does |
|---|---|---|
| `git-sweep.py` | `SessionStart` | Computes real repo state fresh each session. Handles the five traps that make a naive check confidently wrong. Silent when healthy. |
| `post-compact-reorient.py` | `SessionStart(compact)` | Re-orients after context compaction, with named anchors rather than generic advice. |
| `log-skill-usage.py` | `PostToolUse(Skill)` | One JSONL line per skill invocation, so skill audits rest on data instead of impression. |
| `task-health.py` | `SessionStart` | Surfaces scheduled jobs that failed or stopped firing. An alarm nobody reads is the same shape as the problem it was built to catch. Windows Task Scheduler; read-only. Reuses a result under 30 minutes old rather than querying again. |

`post-compact-reorient.py` is registered under **`SessionStart` with `matcher: "compact"`,
not `PostCompact`.** `PostCompact` fires after compaction but cannot inject text into the
model's context, so a reorientation notice printed from it runs and changes nothing. This
distinction is the difference between the hook working and the hook being decorative.

## ⚙️ Install

Download the ZIP from the [latest release](https://github.com/BrinShadewater/Agent-Memory-Starter/releases/latest)
and extract it into a fresh folder. Open a terminal there and try the empty vault offline.
Both commands leave your settings alone.

```bash
python -X utf8 skills/project-memory/scripts/lint_frontmatter.py vault
python -X utf8 hooks/install-hooks.py
```

Look for `0 failed` and `Dry run only`. Then follow [`INSTALL.md`](INSTALL.md) to copy the
vault outside the kit, set `AGENT_VAULT` and `AGENT_PROJECTS`, and apply the hooks you
previewed. **Start a fresh session** so the hooks and skill load.

## ⏱️ The 10-minute version

If you adopt nothing else:

1. Copy `vault/` somewhere and set `AGENT_VAULT`.
2. Install `git-sweep.py` and set `AGENT_PROJECTS`.
3. Read [`vault/10_Rules/verification-discipline.md`](vault/10_Rules/verification-discipline.md).
   It is the highest-value file here.
4. Add `applies_when:` to notes you already have.

## 🔁 Why the rules appear twice

A reviewer noticed that `10_Rules/operating-rules.md` overlaps heavily with what you would
also put in `AGENTS.md`/`CLAUDE.md`, and that `skills/project-memory/SKILL.md` restates much
of the same procedure. That is deliberate, and worth understanding before you "fix" it.

**The two layers load at different times.** The rules files load at wake-up, every session,
unconditionally. The skill loads only when it triggers. An agent that never trips the skill
still gets the rails — that redundancy *is* the safety net. Delete the overlap and you have
a system that behaves correctly only when the skill happens to fire.

**What each layer owns**, if you want to trim rather than delete:

- **Rules files** — the non-negotiables, stated once and briefly. Things whose violation is
  expensive: git safety, secrets, verify-before-asserting.
- **The skill** — *procedure*. The ordered steps, the edge cases, the commands. Detail here
  is cheap because it is only paid when the skill runs.

If you cut, cut *detail from the rules files* and let the skill own it — not the other way
round. Guidance from Anthropic on newer models points the same direction: keep always-loaded
context brief, push detail into on-demand skills.

## 🏷️ Releases and versioning

Read the [changelog](CHANGELOG.md) before upgrading. It records the reason for each change and whether your vault needs to change with it.

If you customise the kit, record the release tag from your ZIP or the commit from
`git rev-parse HEAD` in a checkout. Compare that version with the release you want
before bringing changes into your own vault.

## 📋 Requirements

Python 3.8+, git, and Claude Code (for the hooks and skill; the vault and policies are
plain markdown and need nothing).

Cross-platform. **No bash required** — every script is Python specifically so Windows
users do not need git-bash, and so no path ever has to cross a shell/Python boundary.

## 📄 Licence

MIT. See [`LICENSE`](LICENSE).

The kit bundles no third-party code. One adjacent tool is *pointed at* rather than
included, with its own authors and licence noted in [`tools/README.md`](tools/README.md) —
read that before redistributing anything from this repo alongside it.

## 🧾 Provenance and honesty

This is extracted from a working setup, not designed in the abstract. Every rule with a
war story attached actually happened; the incidents are kept inline **with what went
wrong**, because a rule written from what you intend is prose, and a rule written from
what broke survives contact with the next reader.

Some of the discipline here — trigger-based notes, the anti-capture list, the destination
ladder, bidirectional supersession, evidence-first session close — was adapted from a
learning-loop package shared privately by a friend, which was better on all of those
points than what it replaced. That package layered a learning loop over a local vector
store. **This kit keeps the discipline and drops the store**, because markdown is
inspectable, greppable, diffable, and readable by more than one agent at a time. If you
want semantic retrieval, add it over the top — scope it to retrieval, never storage.

**What this kit has not been tested for:** multiple users, non-Windows hosts beyond
incidental use, and vaults past a few hundred notes. Lexical retrieval plus aliases and
search anchors has been competitive so far; at some scale it will not be.
