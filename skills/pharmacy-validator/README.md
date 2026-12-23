# Pharmacy Validator

Validate records and list every defect for a pharmacy, from exported prescription order
records. Dispensing is safety work: controlled items without a pharmacist check, ageing uncollected orders and expiring stock each put patients or compliance at risk. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw prescription order export into a decision-ready validate without
inventing data: completeness, pharmacy domain rules and risk phrases
(expiring stock; uncollected order) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `order_ref`, `items`, `ready_at`, `collected`.
Metrics read when present: `ready_on_time`, `expiry_risk`, `repeat_due`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `order_ref` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `items_sanity` — items must be a positive count; an empty order cannot be dispensed
- `ready_at_format` — ready_at must be a date/datetime so the collection queue sorts
- `collected_state` — collected must parse to a real yes/no, never free text
- `uncollected_ageing` — uncollected beyond breach days needs patient contact and stock return
- `controlled_check` — controlled item without pharmacist check recorded is blocked
- `ready_on_time_band` — ready-on-time below breach floor means patients wait or leave
- `expiry_risk_band` — lines expiring soon beyond breach means stock rotation failed
- `repeat_due_band` — overdue repeats beyond breach means patients may run out of medication

## Example
`examples/input.json` holds three realistic prescription order records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common pharmacy practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (pharmacy rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
