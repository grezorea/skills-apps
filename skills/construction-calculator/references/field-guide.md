# Field guide — Construction Contractor Calculator

Entity: site task (construction contractor). Key field: `task`
(duplicates are surfaced). Grouping field: `site`.

## Required fields
- `task` (required): site task field; blank counts as missing.
- `site` (required): site task field; blank counts as missing.
- `due` (required): site task field; blank counts as missing.
- `owner` (required): site task field; blank counts as missing.

## Metrics
- `schedule_variance` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `cost_variance` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `snags_open` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases permit missing; material delay.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
