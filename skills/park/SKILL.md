---
name: park
description: Pick one direction from this conversation and keep every other idea as an open-work ticket.
argument-hint: "The direction to continue with, if you know it"
disable-model-invocation: true
---

Split this conversation: one **direction** continues, everything else is **parked** as a ticket, so the user can focus on one idea without losing the others.

Only sort and save. Don't start the work, write a spec or design the parked ideas.

## 1. Collect

List every idea, request, question and concern the user raised, including passing remarks and answers you gave that they never followed up. Read the project's existing open work too, to update a ticket instead of duplicating it.

If the conversation was compacted, work from what you have and tell the user that details from before the compaction may be missing.

Done when every user message is accounted for.

## 2. Settle the direction

Take it from the arguments or from what the user clearly chose. A topic you recommended, or the one discussed most, is not a choice.

If it isn't settled, ask only the questions needed to choose it, each with your recommended answer. If the choice itself needs a deeper discussion, call the Skill tool with "grilling", limited to that choice. Leave the open questions of the other ideas open: they go in their tickets.

## 3. Show the split

Give each item one state, in a short table:

- **Direction**: what continues now, with what is decided and what is still open.
- **Parked**: worth keeping, not now.
- **Dropped**: the user rejected it. Give their reason.

Something counts as decided only if the user said or accepted it. Your own unanswered proposals are open questions.

Wait for the user to confirm or correct the split before writing.

## 4. Save

**Where:** the open-work location the project already has (named in `AGENTS.md` or `CLAUDE.md`, or an existing open-work file), in its own format. Otherwise use `.scratch/open-work/`, and add `/.scratch/` to `.gitignore` before writing if Git doesn't already ignore it.

In `.scratch/open-work/`, write one file per ticket, `<short-slug>.md`, including one for the direction:

```markdown
# <Title>

Status: active | parked | done | dropped
Updated: <YYYY-MM-DD>

## Want
<What the user wants and why, close to their own words.>

## Discussed
<Facts, options, constraints and links, with enough detail to resume without this conversation.>

## Decided
<Only what the user decided. Omit if empty.>

## Open questions
<What must be settled before work starts. Omit if empty.>

## Next step
<One concrete action.>
```

Then list it in `index.md`, active first, one line each: `- [Title](slug.md) · status · next step`. The index never holds details. Dropped items get a file only when the reason would stop someone proposing them again.

Keep vague ideas vague: don't invent requirements to fill a section. Never write passwords, tokens or keys.

Done when every item from step 1 is in a ticket, was dropped, or was already recorded elsewhere.

## 5. Continue

Tell the user in a few lines what was saved and where, then give a short prompt for starting the direction in a new conversation. It names the ticket and doesn't repeat it. Suggest the skill that fits. The user types these, so they may be missing from your own skill list even when installed:

- decisions still open: `/grill-with-docs`
- decided, and too big for one conversation: `/to-spec`
- decided and small: start directly

## Closing a ticket

When its work is finished or dropped, set the status, add one line on the outcome and remove it from `index.md`. Keep the file, because an ignored folder has no Git history.
