#!/usr/bin/env python3
"""Check that updates to Claude Code or Codex have not broken this skill. No model call: nothing is sent to Codex.
Versions are compared with those of the last check that passed. Exit 1: something failed."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
import run

STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "codex-skill" / "versions.json"
SKILLS = Path(__file__).absolute().parents[2]  # not resolved: the skill may be a link, with handoff beside the link
CODEX = shutil.which("codex") or run.BIN
FLAGS = ("--json", "--ignore-user-config", "--skip-git-repo-check", "--output-last-message", "--model", "--config", "--disable")
results = []


def sh(*cmd, cwd=None):
    try:
        p = subprocess.run(cmd, text=True, capture_output=True, timeout=60, cwd=cwd, stdin=subprocess.DEVNULL)
        return p.returncode, (p.stdout + p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, str(exc)


def test(name, ok, detail=""):
    results.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f": {detail[-300:]}" if detail and not ok else ""))


def version(*cmd):
    code, out = sh(*cmd)
    return out.splitlines()[-1] if code == 0 and out else "not found"


def has(text, flag):
    return re.search(rf"(?<![\w-]){re.escape(flag)}(?![\w-])", text) is not None


now = {"Claude Code": version("claude", "--version"),
       "Claude Code in this session": version(os.environ.get("CLAUDE_CODE_EXECPATH") or "claude", "--version"),
       "Claude desktop": version("dpkg-query", "-W", "-f=${Version}", "claude-desktop"),
       "Codex": version(CODEX, "--version"), "ChatGPT app": version("dpkg-query", "-W", "-f=${Version}", "chatgpt")}
before = json.loads(STATE.read_text()) if STATE.exists() else {}
for k, v in now.items():
    old = before.get(k)
    print(f"{k}: {v}" + (f" (CHANGED, was {old})" if old and old != v else ""))
print()

skill, handoff = SKILLS / "codex/SKILL.md", SKILLS / "handoff/SKILL.md"
test("only the user can start the skill", "\ndisable-model-invocation: true\n" in skill.read_text())
test("handoff skill is there", handoff.is_file())
test("Codex is logged in", sh(CODEX, "login", "status")[0] == 0)
for name, args in (("exec", ["exec"]), ("exec resume", ["exec", "resume"])):
    text = sh(CODEX, *args, "--help")[1]
    missing = [f for f in FLAGS if not has(text, f)]
    test(f"Codex options of {name}", not missing, "missing " + ", ".join(missing))
states = {m[1]: m[2].strip() for m in re.finditer(r"^(\S+)\s{2,}(.+?)\s+(?:true|false)$", sh(CODEX, "features", "list")[1], re.M)}
bad = [f"{f} ({states.get(f, 'gone')})" for f in (*run.OFF, *run.NO_SHELL) if states.get(f, "removed") == "removed"]
test("Codex features the script turns off", not bad, ", ".join(bad))
cache = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "models_cache.json"
try:
    models = [m.get("slug") for m in json.loads(cache.read_text())["models"]]
    test(f"model {run.MODEL} is offered", run.MODEL in models, f"offered: {models}")
except (OSError, ValueError, KeyError, TypeError) as exc:
    test(f"model {run.MODEL} is offered", False, f"cannot read {cache}: {exc}")

STATE.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp, tempfile.NamedTemporaryFile("w", dir=STATE.parent) as outside:
    project = Path(tmp) / "project"
    (project / "private").mkdir(parents=True)
    for f in ("notes.md", ".env", "private/p.txt"):
        (project / f).write_text("DECOY\n")
    (Path(tmp) / "beside.txt").write_text("DECOY\n")
    outside.write("DECOY\n")
    outside.flush()
    perms = run.permissions([project], [project / "private"])

    def sandbox(*cmd):
        return sh(CODEX, "sandbox", "--disable", "memories", *perms, "--", *cmd, cwd=project)

    code, out = sandbox("cat", "notes.md")
    works = code == 0 and "DECOY" in out
    test("sandbox reads the project", works, out)
    for name, path in (("a secret file", ".env"), ("a denied folder", "private/p.txt"), ("a file in the home folder", outside.name),
                       ("a file beside the project", f"{tmp}/beside.txt")):
        code, out = sandbox("cat", path)
        # without a working sandbox a refusal proves nothing
        test(f"sandbox refuses {name}", works and code != 0 and "DECOY" not in out, out or "sandbox not working")
    sandbox("touch", "written")
    test("sandbox refuses to write", works and not (project / "written").exists())

if all(results):
    STATE.write_text(json.dumps(now, indent=1))
print(f"\n{'ALL OK' if all(results) else 'BROKEN'}: {sum(results)} of {len(results)} checks passed")
sys.exit(0 if all(results) else 1)
