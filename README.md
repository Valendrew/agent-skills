# Agent skills

Two skills I use with Claude Code and Codex.

- **[park](skills/park/SKILL.md)**: pick one direction from a conversation and save every other idea as an open-work ticket. Works in Claude Code and Codex.
- **[codex](skills/codex/SKILL.md)**: from Claude Code, ask Codex to evaluate a plan, research a question or answer a follow-up. Codex runs read-only. It needs the Codex CLI or the ChatGPT desktop app on Linux.

Both use skills from [mattpocock/skills](https://github.com/mattpocock/skills): `park` calls `grilling`, `codex` reads `handoff`.

[Coding agent pro tips](coding-agent-pro-tips.md) is a short list of habits that save tokens and time.

## Prompts

Copy one into a chat and fill in the parts in braces.

- **[Prompt writing](prompts/prompt-writing.md)**: write or improve a prompt.
- **[Reddit research](prompts/reddit-research.md)**: answer a question from people's direct experience, then check the facts.
- **[Community search](prompts/community-search.md)**: look deeper at the products from a first comparison.

## Install

```bash
git clone https://github.com/Valendrew/agent-skills.git ~/Projects/agent-skills
mkdir -p ~/.agents/skills ~/.claude/skills
ln -s ~/Projects/agent-skills/skills/park ~/.agents/skills/park
ln -s ~/Projects/agent-skills/skills/park ~/.claude/skills/park
ln -s ~/Projects/agent-skills/skills/codex ~/.claude/skills/codex
```

`python3 ~/.claude/skills/codex/scripts/check.py` checks that the `codex` skill still works after an update. It sends nothing to the model.
