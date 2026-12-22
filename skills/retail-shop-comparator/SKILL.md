---
name: retail-shop-comparator
description: Compare two record sets and explain differences for a retail shop (product line records: sku, category, stock, price), tracking sell_through, stock_cover_days, margin and watching dead stock / price label mismatch. Use when a retail shop team needs this comparator done from exported records. Offline, approval-gated, never invents missing data.
---

# Retail Shop Comparator

## Workflow
1. Confirm the export source and lawful basis; required fields: sku, category, stock, price.
2. Run `python3 scripts/tool.py examples/input.json` on the real export (same JSON shape).
3. Review output with a human: every finding/score/plan step is explained; missing stays blank.
4. Approve next actions explicitly — this skill never sends, publishes or spends by itself.
5. Feed outcomes back (replies, corrections, opt-outs) before the next run.

## Domain rules
- Entity: product line. Metrics: sell_through, stock_cover_days, margin.
- Risks watched: dead stock; price label mismatch.
- Detail: [references/method.md](references/method.md).

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
