---
style: Keep this note short. One line per tip, with its reason. No long, difficult or unnecessary examples. Remove tips that expire.
---

# Coding agent pro tips

## Token usage

Checked 2026-12-24 on Codex. Check again after a major update.

- **Put commands that always run together in one script.** Running them one by one re-sends the whole conversation after each command.
- **Print one short line per success, and only the failed step's output on error.** Save the full logs to a file. Everything printed is re-sent with each later command.
- **Start a new session for each feature.** The longer the conversation, the more each command costs.
- **Pre-approve only safe, specific commands.** This avoids automatic reviews, but in Codex approved commands run outside the sandbox.

## Tools

- **Prefer a service's command-line tool over its connector, for example `gh`, `wrangler` or `neonctl`.** You log in once, and the same commands also work in scripts and scheduled jobs with no agent running.
