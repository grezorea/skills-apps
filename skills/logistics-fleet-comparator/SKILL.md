---
name: logistics-fleet-comparator
description: Logistics And Fleet Comparator — compare two record sets and explain differences for a logistics and fleet (shipment records: shipment_id, origin, destination, eta), tracking on_time_rate, cost_per_km, damage_claims and watching delayed eta / missing pod. Use when a logistics and fleet team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Logistics And Fleet Comparator

Freight margin leaks through late ETAs, cost per kilometre and damage: a delivered shipment without proof of delivery cannot be invoiced or defended. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of shipment records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   shipment_id, origin, destination, eta. Metrics read when present:
   on_time_rate, cost_per_km, damage_claims.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   logistics and fleet rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (logistics and fleet)
- `eta_format`: eta must be YYYY-MM-DD (optional HH:MM) so the board sorts by arrival.
- `lane_sanity`: origin equal to destination is a booking defect, not a lane.
- `status_vocabulary`: status must be booked/collected/in-transit/out-for-delivery/delivered/returned.
- `pod_gate`: delivered without proof of delivery recorded blocks invoicing.
- `late_not_delivered`: days_late above zero while not delivered needs a revised ETA to the customer.
- `on_time_band`: on-time rate below breach floor breaks the service promise.
- `cost_per_km_band`: cost per km beyond breach means the lane loses money at current rates.
- `damage_band`: damage claims beyond breach point at handling, not luck.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `shipment_id` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
