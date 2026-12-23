# Field guide — Pharmacy Classifier

Entity: prescription order (pharmacy). Key field: `order_ref`
(duplicates are surfaced). Grouping field: `collected`.

## Required fields
- `order_ref` (required): prescription order field; blank counts as missing.
- `items` (required): prescription order field; blank counts as missing.
- `ready_at` (required): prescription order field; blank counts as missing.
- `collected` (required): prescription order field; blank counts as missing.

## Metrics
- `ready_on_time` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `expiry_risk` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `repeat_due` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases expiring stock; uncollected order.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
