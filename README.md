# Grezorea Skills — Apps

Advanced AI agent skills by **Grezorea** — not text-only prompts. Every
skill ships with working code (Python, standard library first), references,
examples and tests, so an AI agent can actually do the work, not just talk
about it. Built with a human touch: clear workflows, honest guardrails, and
output a person can review and trust.

## What this category is for

Platform-use skills: how an AI agent actually gets work done inside a specific app or platform (CRM, e-commerce, accounting, support desk, spreadsheet, social, marketplace and similar), via its official API where one exists, or a documented, terms-respecting workflow where it does not. One skill = one app + one job done well, not a raw connector dump.

**Who it is for:** Operators and agencies who need an agent to complete a named job in a named tool, with approval gates before anything is sent, published or charged.

App names are used descriptively only; Grezorea is not affiliated with or endorsed by the app owners. Skills must respect each platform's terms of service and rate limits, never ask for or store passwords, and use the user's own authorised API access.

## Skills index

| Skill | What it is for | Code | Provenance | Licence |
|---|---|---|---|---|
| [shopify-store-audit](skills/shopify-store-audit/) | Audit a Shopify products CSV export for catalogue quality with score and fix list | `scripts/audit_store.py` | Grezorea (clean-room redesign) | Grezorea non-commercial |
| [slack-workflow-drafter](skills/slack-workflow-drafter/) | Draft Slack messages and workflow specs with approval gates; never posts | `scripts/draft_slack.py` | Grezorea (clean-room redesign) | Grezorea non-commercial |
| [notion-workspace-organizer](skills/notion-workspace-organizer/) | Plan-only Notion reorganisation proposal from exported page list | `scripts/plan_notion.py` | Grezorea (clean-room redesign) | Grezorea non-commercial |

More skills are added continuously, quality gate first
(see [CONTRIBUTING.md](CONTRIBUTING.md)).

## How to use in an AI agent

1. Copy a skill folder into your agent's skills directory (Claude Skills
   compatible layout: `SKILL.md` + `scripts/` + `references/`). The same
   layout works with other agents that read a `SKILL.md` instruction file.
2. The agent reads the `SKILL.md` frontmatter to decide when the skill
   applies, then follows the workflow and runs the bundled scripts.
3. Or run any script directly:
   `python3 skills/<name>/scripts/<tool>.py --help`
4. Before first use, read the skill's guardrails and licence/provenance
   line. Skills that touch other people stop for your approval first —
   that pause is part of the skill, not a bug.

## Licence

Grezorea-authored skills: **non-commercial use and distribution only** —
use them in AI agents and distribute them free with attribution to
Grezorea; do **not sell** them in any form. Imported/community skills keep
their **original licence and attribution**, which always govern that skill.
See [LICENSE.md](LICENSE.md) — read it before redistributing anything.

## The Grezorea skills family

| Repository | Category |
|---|---|
| [grezorea/skills](https://github.com/grezorea/skills) | Official — Grezorea-authored business-role skills |
| [grezorea/skills-community](https://github.com/grezorea/skills-community) | Community — contributed/curated, original licence + attribution kept |
| [grezorea/skills-developers](https://github.com/grezorea/skills-developers) | Developers — coding, testing, DevOps, API workflows |
| [grezorea/skills-apps](https://github.com/grezorea/skills-apps) | Apps — platform-use skills, one app + one job |
| [grezorea/skills-interactions](https://github.com/grezorea/skills-interactions) | Interactions — browser/screen, handoff, approval, multi-agent |

## About Grezorea

Grezorea implements AI across an organisation's systems and workflows so
work moves at the speed of thought — efficiently and at low cost.
https://grezorea.com · hello@grezorea.com

Skill by Grezorea — https://grezorea.com


## Bulk wave 1 — 2026-12-22 (50 new verified skills)

Domain-specific skills (25 business domains x 10 task algorithms across the family), each with working script, example, references and offline tests; quality gate verified. Full list: `construction-audit`, `construction-calculator`, `construction-classifier`, `construction-comparator`, `construction-extractor`, `construction-planner`, `construction-scorer`, `construction-sequencer`, `construction-summariser`, `construction-validator`, `hotel-hospitality-audit`, `hotel-hospitality-calculator`, `hotel-hospitality-classifier`, `hotel-hospitality-comparator`, `hotel-hospitality-extractor`, `hotel-hospitality-planner`, `hotel-hospitality-scorer`, `hotel-hospitality-sequencer`, `hotel-hospitality-summariser`, `hotel-hospitality-validator`, `logistics-fleet-audit`, `logistics-fleet-calculator`, `logistics-fleet-classifier`, `logistics-fleet-comparator`, `logistics-fleet-extractor`, `logistics-fleet-planner`, `logistics-fleet-scorer`, `logistics-fleet-sequencer`, `logistics-fleet-summariser`, `logistics-fleet-validator`, `pharmacy-audit`, `pharmacy-calculator`, `pharmacy-classifier`, `pharmacy-comparator`, `pharmacy-extractor`, `pharmacy-planner`, `pharmacy-scorer`, `pharmacy-sequencer`, `pharmacy-summariser`, `pharmacy-validator`, `retail-shop-audit`, `retail-shop-calculator`, `retail-shop-classifier`, `retail-shop-comparator`, `retail-shop-extractor`, `retail-shop-planner`, `retail-shop-scorer`, `retail-shop-sequencer`, `retail-shop-summariser`, `retail-shop-validator`, `shopify-store-audit`

## Bulk wave 1 deepening — 2026-12-23 (50 skills, depth-gate verified)

Depth audit 2026-12-22: bulk wave 1 shipped shallow (6 files, ~177 lines) and did not count as verified. All 50 bulk skills in this repo are now deepened and depth-gate verified (construction earlier 2026-12-23; hotel-hospitality, logistics-fleet, pharmacy, retail-shop fresh-verified and published 2026-12-23 evening, 280 tests passing). Each skill now: 11 files, domain rule pack + algorithm engine + CLI modules, references/method.md 40+ lines, normal + edge examples, tests covering normal/edge/invalid. Full list: `construction-audit`, `construction-calculator`, `construction-classifier`, `construction-comparator`, `construction-extractor`, `construction-planner`, `construction-scorer`, `construction-sequencer`, `construction-summariser`, `construction-validator`, `hotel-hospitality-audit`, `hotel-hospitality-calculator`, `hotel-hospitality-classifier`, `hotel-hospitality-comparator`, `hotel-hospitality-extractor`, `hotel-hospitality-planner`, `hotel-hospitality-scorer`, `hotel-hospitality-sequencer`, `hotel-hospitality-summariser`, `hotel-hospitality-validator`, `logistics-fleet-audit`, `logistics-fleet-calculator`, `logistics-fleet-classifier`, `logistics-fleet-comparator`, `logistics-fleet-extractor`, `logistics-fleet-planner`, `logistics-fleet-scorer`, `logistics-fleet-sequencer`, `logistics-fleet-summariser`, `logistics-fleet-validator`, `pharmacy-audit`, `pharmacy-calculator`, `pharmacy-classifier`, `pharmacy-comparator`, `pharmacy-extractor`, `pharmacy-planner`, `pharmacy-scorer`, `pharmacy-sequencer`, `pharmacy-summariser`, `pharmacy-validator`, `retail-shop-audit`, `retail-shop-calculator`, `retail-shop-classifier`, `retail-shop-comparator`, `retail-shop-extractor`, `retail-shop-planner`, `retail-shop-scorer`, `retail-shop-sequencer`, `retail-shop-summariser`, `retail-shop-validator`
