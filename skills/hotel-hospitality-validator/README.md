# Hotel And Hospitality Validator

Validate records and list every defect for a hotel and hospitality, from exported guest stay
records. A room-night is perishable and overselling is a guest-facing failure: occupancy above 100%, unacknowledged special requests and zero-rate confirmed stays each break the stay before it starts. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw guest stay export into a decision-ready validate without
inventing data: completeness, hotel and hospitality domain rules and risk phrases
(overbooking; special request missed) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `booking_ref`, `room_type`, `check_in`, `nights`.
Metrics read when present: `occupancy`, `adr`, `cancellation_rate`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `booking_ref` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `check_in_format` — check_in must be YYYY-MM-DD so arrivals sort and dedupe
- `nights_sanity` — nights must be a positive whole number within a sane stay length
- `room_type_vocabulary` — room_type must be a known inventory category, not free text
- `status_vocabulary` — status must be confirmed/checked-in/checked-out/cancelled/no-show
- `occupancy_ceiling` — occupancy above 100% means more stays sold than rooms exist
- `cancellation_band` — cancellation rate beyond breach means the forecast cannot be trusted
- `adr_sanity` — a confirmed stay with adr zero or negative is a rate-loading defect
- `special_request_ack` — special requests recorded but not acknowledged will be missed at check-in

## Example
`examples/input.json` holds three realistic guest stay records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common hotel and hospitality practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (hotel and hospitality rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
