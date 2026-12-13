"""Check an extracted release offline. Only run on a trusted copy of the project."""

import ast
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = """
README.md LICENSE RELEASE.md CHANGELOG.md
INSTALL.md
MANIFEST.md
hooks/install-hooks.py
hooks/git-sweep.py
hooks/log-skill-usage.py
hooks/task-health.py
hooks/post-compact-reorient.py
vault/schema.md
scripts/check_export_safe.py
skills/project-memory/scripts/lint_frontmatter.py
""".split()
SKILLS = {
    "project-memory": "skills/project-memory/SKILL.md",
    "skill-maintenance": "skills/skill-maintenance/SKILL.md",
    "site-scaffold": "skills/site-scaffold/SKILL.md",
}


def check_files():
    for name in REQUIRED:
        if not (ROOT / name).is_file():
            raise SystemExit(f"Missing {name}")
    for name, path in SKILLS.items():
        text = (ROOT / path).read_text("utf-8")
        front = re.match(r"---\n(.+?)\n---\n", text, re.S)
        if not front or f"name: {name}" not in front[1].splitlines() or "description: " not in front[1]:
            raise SystemExit(f"Invalid skill header in {path}")

    for path in ROOT.rglob("*"):
        local = path.relative_to(ROOT)
        if path.name in {"identifiers.local.txt", "scrub_private.txt", ".env", ".git"}:
            raise SystemExit(f"Local file in archive: {local}")
        if path.suffix == ".py":
            ast.parse(path.read_bytes(), filename=str(local))
        if path.suffix == ".md":
            text = re.sub(r"```.*?```", "", path.read_text("utf-8-sig"), flags=re.S)
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if "://" in link or link.startswith(("#", "mailto:")):
                    continue
                target = (path.parent / unquote(link.split("#")[0])).resolve()
                if not target.is_relative_to(ROOT) or not target.exists():
                    raise SystemExit(f"{local}: broken local link {link}")


def check_example(home):
    env = dict(os.environ, PYTHONUTF8="1", HOME=str(home), USERPROFILE=str(home))

    def run(*args, cwd=ROOT):
        subprocess.run([sys.executable, *args], cwd=cwd, env=env, check=True)

    import json

    run("scripts/check_export_safe.py")
    run("skills/project-memory/scripts/lint_frontmatter.py", "vault")
    settings = home / ".claude" / "settings.json"
    settings.parent.mkdir()
    original = b'{"fixture": true}'
    settings.write_bytes(original)
    run("hooks/install-hooks.py")
    if settings.read_bytes() != original or (settings.parent / "hooks").exists():
        raise SystemExit("Dry run wrote to the temporary home")
    for _ in range(2):
        run("hooks/install-hooks.py", "--apply")
    backups = list(settings.parent.glob("settings.json.pre-kit-*"))
    if len(backups) != 2 or original not in [path.read_bytes() for path in backups]:
        raise SystemExit("Repeat installation lost a settings backup")
    current = json.loads(settings.read_text("utf-8"))
    if current.get("fixture") is not True or sum(map(len, current["hooks"].values())) != 4:
        raise SystemExit("Settings or hook count changed unexpectedly")


if __name__ == "__main__":
    check_files()
    with tempfile.TemporaryDirectory() as tmp:
        check_example(Path(tmp))
    print("Package checks passed.")
