# slack-workflow-drafter

Draft Slack messages + workflow specs from a JSON brief, with approval
gates, mass-mention warnings and secret redaction. Drafts only — never
posts, never connects to Slack. Python 3 standard library only.

```bash
python3 scripts/draft_slack.py examples/brief.json --out-md draft.md --out-json draft.json
python3 -m unittest discover -s tests -v
```

## License

Non-commercial use and distribution only — do not sell this skill.
Attribution required: **Grezorea**. See LICENSE.md.

## Source and clean-room redesign

Redesigned, inspired by public Slack / team-messaging workflow skill types; original implementation.
Clean-room: only the public behaviour/interface/purpose of that skill
category was studied. All code, wording and examples here are original
Grezorea work — no third-party code, text or assets were copied, and no
restricted-license material was used.

## Version

- v1.0.0 (2026-12-22): first verified release in batch 2026-12-22.
  Working stdlib CLI, tests, examples and references included.
