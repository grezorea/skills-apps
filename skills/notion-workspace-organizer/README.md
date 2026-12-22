# notion-workspace-organizer

Plan-only Notion cleanup: analyse an exported page list (CSV/JSON) for
duplicates, orphans, stale/untitled pages and deep nesting, and produce
an approval-gated reorganisation plan. Never connects to Notion, never
changes anything. Python 3 standard library only.

```bash
python3 scripts/plan_notion.py examples/pages.csv --reference-date 2026-12-22 --out-md plan.md
python3 -m unittest discover -s tests -v
```

## License

Non-commercial use and distribution only — do not sell this skill.
Attribution required: **Grezorea**. See LICENSE.md.

## Source and clean-room redesign

Redesigned, inspired by public Notion / knowledge-base organisation skill types; original implementation.
Clean-room: only the public behaviour/interface/purpose of that skill
category was studied. All code, wording and examples here are original
Grezorea work — no third-party code, text or assets were copied, and no
restricted-license material was used.

## Version

- v1.0.0 (2026-12-22): first verified release in batch 2026-12-22.
  Working stdlib CLI, tests, examples and references included.
