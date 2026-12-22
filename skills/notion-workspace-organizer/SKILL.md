---
name: notion-workspace-organizer
description: Analyse an exported Notion page list (CSV or JSON with title, parent, last edited, owner) and produce a plan-only reorganisation proposal — duplicate titles, orphan pages, stale pages, untitled pages, over-deep nesting and a proposed tree — where every move/rename/archive step needs human approval. Use when a Notion workspace has become messy and the user wants an organisation plan. Plan-only by design: it never connects to Notion and never moves, renames or deletes anything.
license: Non-commercial use and distribution with attribution to Grezorea; selling is not permitted. See LICENSE.md.
---

# Notion Workspace Organizer (plan-only)

See the mess clearly, agree the plan, then a human makes the changes in
Notion. This skill plans; it never touches the workspace.

## When to use

- "Our Notion is a mess — where do we start?"
- Before a team onboarding or wiki cleanup.
- Finding duplicates, orphans and stale pages nobody owns.

## Workflow

1. **Export the page list.** From Notion (Settings → Export, or a database
   view) or any list the user can produce, as CSV/JSON with columns:
   `title,parent,last_edited,owner` (`parent` = parent page title or id).
   See `examples/pages.csv`. Confirm the user may review this workspace.
2. **Run the analysis** (Python 3, standard library only, offline):
   ```bash
   python3 scripts/plan_notion.py pages.csv --stale-days 180 --out-md plan.md --out-json plan.json
   ```
   Finds: duplicate titles, orphans (parent not in the list), untitled
   pages, stale pages (not edited within `--stale-days` of
   `--reference-date`, default today), pages nested deeper than
   `--max-depth` (default 4), and parent cycles.
3. **Review the proposed tree with the workspace owner.** The proposal
   keeps the existing top-level structure and lists suggested actions —
   each one marked *approval required*. Nothing is auto-decided:
   a "stale" page may be a legal record; a duplicate may be intentional.
4. **Agree owners and a top-level structure** (few, obvious sections;
   one home per topic). Decide archive vs keep for stale pages with the
   page owners, not for them.
5. **A human applies the approved steps in Notion**, a section at a time,
   checking links after each move. Re-export and re-run to verify.

## Human touch

- Organisation serves the people who search at 9am under pressure:
  name pages the way a new joiner would search for them.
- Announce big moves in advance and leave a pointer page where a popular
  page used to live; broken bookmarks erode trust fast.
- Archive, don't delete, until the team has lived with the new structure.

## Guardrails

- **Plan-only:** no Notion connection, no moves, renames, archives or
  deletions are performed by this skill. Every action needs the
  workspace owner's explicit approval and is done by a human.
- Page titles can contain sensitive project/client names — keep exports
  and plans inside the team; do not paste them into public tools.
- Stale/duplicate flags are heuristics from the export data, not proof a
  page is useless. The owner decides.
