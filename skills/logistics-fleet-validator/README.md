# Logistics And Fleet Validator

Validate records and list every defect for a logistics and fleet, from exported shipment
records. Freight margin leaks through late ETAs, cost per kilometre and damage: a delivered shipment without proof of delivery cannot be invoiced or defended. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw shipment export into a decision-ready validate without
inventing data: completeness, logistics and fleet domain rules and risk phrases
(delayed eta; missing pod) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `shipment_id`, `origin`, `destination`, `eta`.
Metrics read when present: `on_time_rate`, `cost_per_km`, `damage_claims`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `shipment_id` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `eta_format` — eta must be YYYY-MM-DD (optional HH:MM) so the board sorts by arrival
- `lane_sanity` — origin equal to destination is a booking defect, not a lane
- `status_vocabulary` — status must be booked/collected/in-transit/out-for-delivery/delivered/returned
- `pod_gate` — delivered without proof of delivery recorded blocks invoicing
- `late_not_delivered` — days_late above zero while not delivered needs a revised ETA to the customer
- `on_time_band` — on-time rate below breach floor breaks the service promise
- `cost_per_km_band` — cost per km beyond breach means the lane loses money at current rates
- `damage_band` — damage claims beyond breach point at handling, not luck

## Example
`examples/input.json` holds three realistic shipment records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common logistics and fleet practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (logistics and fleet rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
