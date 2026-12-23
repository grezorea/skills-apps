# Field guide — Retail Shop Summariser

Entity: product line (retail shop). Key field: `sku`
(duplicates are surfaced). Grouping field: `category`.

## Required fields
- `sku` (required): product line field; blank counts as missing.
- `category` (required): product line field; blank counts as missing.
- `stock` (required): product line field; blank counts as missing.
- `price` (required): product line field; blank counts as missing.

## Metrics
- `sell_through` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `stock_cover_days` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `margin` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases dead stock; price label mismatch.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
