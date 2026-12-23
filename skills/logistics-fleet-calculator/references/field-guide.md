# Field guide — Logistics And Fleet Calculator

Entity: shipment (logistics and fleet). Key field: `shipment_id`
(duplicates are surfaced). Grouping field: `destination`.

## Required fields
- `shipment_id` (required): shipment field; blank counts as missing.
- `origin` (required): shipment field; blank counts as missing.
- `destination` (required): shipment field; blank counts as missing.
- `eta` (required): shipment field; blank counts as missing.

## Metrics
- `on_time_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `cost_per_km` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `damage_claims` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases delayed eta; missing pod.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
