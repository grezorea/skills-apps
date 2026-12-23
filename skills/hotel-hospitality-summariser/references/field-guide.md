# Field guide — Hotel And Hospitality Summariser

Entity: guest stay (hotel and hospitality). Key field: `booking_ref`
(duplicates are surfaced). Grouping field: `room_type`.

## Required fields
- `booking_ref` (required): guest stay field; blank counts as missing.
- `room_type` (required): guest stay field; blank counts as missing.
- `check_in` (required): guest stay field; blank counts as missing.
- `nights` (required): guest stay field; blank counts as missing.

## Metrics
- `occupancy` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `adr` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `cancellation_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases overbooking; special request missed.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
