---
name: logistics-fleet-comparator
description: Compare two record sets and explain differences for a logistics and fleet (shipment records: shipment_id, origin, destination, eta), tracking on_time_rate, cost_per_km, damage_claims and watching delayed eta / missing pod. Use when a logistics and fleet team needs this comparator done from exported records. Offline, approval-gated, never invents missing data.
---

# Logistics And Fleet Comparator

## Workflow
1. Confirm the export source and lawful basis; required fields: shipment_id, origin, destination, eta.
2. Run `python3 scripts/tool.py examples/input.json` on the real export (same JSON shape).
3. Review output with a human: every finding/score/plan step is explained; missing stays blank.
4. Approve next actions explicitly — this skill never sends, publishes or spends by itself.
5. Feed outcomes back (replies, corrections, opt-outs) before the next run.

## Domain rules
- Entity: shipment. Metrics: on_time_rate, cost_per_km, damage_claims.
- Risks watched: delayed eta; missing pod.
- Detail: [references/method.md](references/method.md).

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
