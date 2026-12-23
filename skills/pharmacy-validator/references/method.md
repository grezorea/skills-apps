# Method — Pharmacy Validator

## What this skill does
It validate records and list every defect for a pharmacy. Dispensing is safety work: controlled items without a pharmacist check, ageing uncollected orders and expiring stock each put patients or compliance at risk. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
order_ref, items, ready_at, collected; metrics ready_on_time, expiry_risk, repeat_due are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every prescription order record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: expiring stock; uncollected order),
3 blocked (a hard pharmacy rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `items_sanity` — items must be a positive count; an empty order cannot be dispensed.
2. `ready_at_format` — ready_at must be a date/datetime so the collection queue sorts.
3. `collected_state` — collected must parse to a real yes/no, never free text.
4. `uncollected_ageing` — uncollected beyond breach days needs patient contact and stock return.
5. `controlled_check` — controlled item without pharmacist check recorded is blocked.
6. `ready_on_time_band` — ready-on-time below breach floor means patients wait or leave.
7. `expiry_risk_band` — lines expiring soon beyond breach means stock rotation failed.
8. `repeat_due_band` — overdue repeats beyond breach means patients may run out of medication.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `ready_on_time_watch` = 0.95
- `ready_on_time_breach` = 0.85
- `expiry_risk_watch` = 5
- `expiry_risk_breach` = 20
- `repeat_due_watch` = 10
- `repeat_due_breach` = 30
- `uncollected_watch_days` = 3
- `uncollected_breach_days` = 7
These are starting points from common pharmacy practice, not
universal truth. A high-volume business and a boutique firm should tune
them differently; change the config, re-run the tests, and note the change
with the output so results stay comparable over time.

## How the validate uses severity
The engine (`scripts/engine.py`) is specific to the validate task: it consumes
severity, reasons, missing fields and metric verdicts from the domain pack
and shapes them into type, format, vocabulary and cross-field defects, no fixes invented. Weights in the domain pack differ per task,
so a sibling skill's output is not interchangeable with this one.

## Edge cases handled
- Blank/absent required fields: reported, severity raised, never filled.
- Wrong types (text where a number belongs): metric verdict `unknown`,
  defect listed by the validator, no crash anywhere.
- Non-object rows: severity blocked with an explicit reason.
- Duplicate `order_ref` keys: surfaced, since they double-count totals.
- Rates as percents vs fractions: normalised only where the pack documents.
- Empty input: a valid empty result, not an error.
- Invalid JSON / wrong shape: exit code 2, error on stderr, no partial output.

## Verification
`tests/test_tool.py` covers the normal example, the edge example, empty
input, domain-rule firing (clean and blocked samples), and invalid-input
exit codes. Run `python3 -m unittest discover -s tests -v` after any
threshold or rule change; a red suite means do not trust the output.

## Human approval points
Review reasons before acting; approve any external message, charge or
publish separately and explicitly. Record outcomes (corrections, replies,
opt-outs) and feed them back before the next run.

## Limitations
Literal risk-phrase matching, threshold-based judgement, and export quality
bound the result. This skill explains its reasoning so a human can overrule
it — that overrule, recorded, is part of the method.
