# Retail Shop Validator

Validate records and list every defect for a retail shop, from exported product line
records. Shelf cash sits in stock: slow sell-through with months of cover is dead capital, while a label price that disagrees with the till price is a trust and compliance failure. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw product line export into a decision-ready validate without
inventing data: completeness, retail shop domain rules and risk phrases
(dead stock; price label mismatch) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `sku`, `category`, `stock`, `price`.
Metrics read when present: `sell_through`, `stock_cover_days`, `margin`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `sku` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `stock_sanity` — stock must be a non-negative count; negative stock is a till/export defect
- `price_sanity` — price must be positive on a listed product line
- `label_price_match` — label_price differing from price must be fixed before trading
- `sell_through_band` — sell-through below breach floor with stock on hand is dead capital
- `stock_cover_band` — cover beyond breach days ties up cash; cover under a week risks stockout
- `margin_band` — negative margin sells at a loss; margin under watch needs a pricing decision
- `zero_stock_selling` — zero stock with positive sell-through is an inventory inconsistency
- `category_vocabulary` — category outside the known set breaks range reporting

## Example
`examples/input.json` holds three realistic product line records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common retail shop practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (retail shop rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
