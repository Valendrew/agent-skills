#!/usr/bin/env python3
"""Run Codex headless on the user's ChatGPT subscription, read-only. Usage: see ../SKILL.md.

A permission profile limits what it reads, because Codex's own read-only sandbox can read the whole disk. The user's Codex
configuration is ignored, so no MCP server, app or memory of other chats can reach past that limit."""

import argparse
import fnmatch
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

MODEL, EFFORT = "gpt-6.3-astra", "medium"
BIN = "/usr/lib/chatgpt/resources/codex"  # the ChatGPT desktop app's Codex
TIMEOUT = 1800
OFF = ("plugins", "apps", "memories", "browser_use", "browser_use_external", "in_app_browser", "computer_use")
NO_SHELL = ("shell_tool", "unified_exec")
SECRET = (".env", ".env.*", "*.env", ".envrc", "*.pem", "*.key", "*.p12", "*.pfx", "id_rsa*", "id_ed25519*", "credentials*",
          "client_secret*", "secrets.*", "auth.json", ".netrc", ".npmrc", ".pypirc", ".git-credentials")
PUBLIC = ("*.example", "*.sample", "*.template", "*.pub")
SKIP = {".git", "node_modules"}
PROMPTS = Path(__file__).resolve().parent.parent / "prompts"


def fail(why):
    sys.exit(f"CODEX FAILED: {why}")


def git_root():
    p = subprocess.run(["git", "rev-parse", "--show-toplevel"], text=True, capture_output=True)
    root = Path(p.stdout.strip()).resolve() if p.returncode == 0 and p.stdout.strip() else None
    return None if root in (None, Path.home(), Path("/")) else root


def secrets(folder):
    """Files with secret-like names; dependency folders and virtual environments are not searched."""
    found = []
    for base, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP and not (Path(base) / d / "pyvenv.cfg").exists()]
        found += [Path(base) / f for f in files if any(fnmatch.fnmatch(f.lower(), s) for s in SECRET)
                  and not any(fnmatch.fnmatch(f.lower(), s) for s in PUBLIC)]
    return found


def permissions(read, deny):
    memories = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "memories"  # Codex opens it by itself
    rules = {":minimal": "read", **{str(f): "read" for f in read}, **({str(memories): "deny"} if memories.exists() else {})}
    rules |= {str(p): "deny" for p in [*deny, *(s for f in read for s in secrets(f))]}
    table = ",".join(f"{json.dumps(k)}={json.dumps(v)}" for k, v in rules.items())
    return ["-c", 'default_permissions="ask"', "-c", f"permissions.ask.filesystem={{{table}}}",
            "-c", "permissions.ask.network.enabled=false"]


def events(stdout):
    for line in stdout.splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(e, dict):
            yield e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["evaluate", "research", "ask"])
    ap.add_argument("run", type=Path, help="run folder: the answer and the session are saved there")
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--read", action="append", default=[], type=Path)
    ap.add_argument("--deny", action="append", default=[], type=Path)
    a = ap.parse_args()

    run, state_file = a.run.resolve(), a.run.resolve() / "state.json"
    if not run.is_dir():
        fail(f"no run folder {run}")
    for f in a.files:
        if not f.is_file():
            fail(f"no file {f}")
    if a.mode == "ask":
        if a.read or a.deny:
            fail("ask reuses the access of its run: no --read or --deny")
        if not state_file.exists():
            fail(f"no earlier run in {run}")
        state = json.loads(state_file.read_text())
        prompt = a.files[0].read_text(encoding="utf-8")
    else:
        root = git_root()
        read = [p for p in [root, *(r.resolve() for r in a.read)] if p]
        deny = [d.resolve() for d in a.deny]
        for p in [*read, *deny]:
            if not p.exists():
                fail(f"no such path {p}")
        state = {"read": [str(p) for p in read], "deny": [str(p) for p in deny], "session": "", "count": 0}
        docs = "\n\n".join(f'<document name="{f.name}">\n{f.read_text(encoding="utf-8").strip()}\n</document>' for f in a.files)
        prompt = f"{(PROMPTS / f'{a.mode}.md').read_text(encoding='utf-8').strip()}\n\n{docs}\n"

    read, deny = [Path(p) for p in state["read"]], [Path(p) for p in state["deny"]]
    cwd = read[0] if read else run / "empty"
    cwd.mkdir(exist_ok=True)
    out = run / f"answer-{state['count'] + 1}.md"
    binary = shutil.which("codex") or BIN
    cmd = [binary, "exec", *(["resume"] if a.mode == "ask" else []), "--json", "--ignore-user-config",
           "--skip-git-repo-check", "-c", 'web_search="live"',  # --search before exec stays cached
           "-c", 'approval_policy="never"', *permissions(read, deny), "-o", str(out), "-m", MODEL,
           "-c", f'model_reasoning_effort="{EFFORT}"']
    for feature in (*OFF, *(() if read else NO_SHELL)):
        cmd += ["--disable", feature]
    cmd += [state["session"], "-"] if a.mode == "ask" else ["-"]
    try:
        p = subprocess.run(cmd, input=prompt, text=True, capture_output=True, timeout=TIMEOUT, cwd=cwd)
    except FileNotFoundError:
        fail(f"Codex not found: {binary}")
    except subprocess.TimeoutExpired:
        fail(f"no answer after {TIMEOUT} s")

    log = list(events(p.stdout))
    if p.returncode or not out.exists() or not out.read_text(encoding="utf-8").strip():
        errors = [e.get("message") or (e.get("error") or {}).get("message") for e in log if e.get("type") in ("error", "turn.failed")]
        fail(f"exit {p.returncode}: {next((m for m in reversed(errors) if m), '') or p.stderr[-400:].strip() or 'no answer'}")
    state["session"] = next((e["thread_id"] for e in log if e.get("type") == "thread.started"), state["session"])
    state["count"] += 1
    state_file.write_text(json.dumps(state, indent=1))
    print(f"Answer: {out}\nCould read: {', '.join(state['read']) or 'the brief only'}")


if __name__ == "__main__":
    main()
