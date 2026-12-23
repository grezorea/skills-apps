# Method — Construction Contractor Validator

## What this skill does
It validate records and list every defect for a construction contractor. Site work is permit-gated and sequence-bound: starting without an approved permit or closing with open snags converts programme slip into rework and liability. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
task, site, due, owner; metrics schedule_variance, cost_variance, snags_open are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every site task record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: permit missing; material delay),
3 blocked (a hard construction contractor rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `due_format` — due must be YYYY-MM-DD so the programme sorts by urgency.
2. `status_vocabulary` — status must be not-started/in-progress/blocked/complete/handed-over.
3. `permit_gate` — in-progress work whose permit is missing or pending is blocked, not merely late.
4. `schedule_variance_band` — days behind programme beyond breach means successors must be re-sequenced.
5. `cost_variance_band` — cost overrun beyond breach means the valuation no longer covers the work.
6. `snags_band` — open snags beyond breach means handover quality is not credible.
7. `complete_with_snags` — complete/handed-over with snags still open is a contradiction to resolve.
8. `blocked_without_reason` — blocked status without a recorded blocker reason cannot be escalated.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `schedule_watch_days` = 3
- `schedule_breach_days` = 10
- `cost_variance_watch` = 0.05
- `cost_variance_breach` = 0.15
- `snags_watch` = 5
- `snags_breach` = 20
These are starting points from common construction contractor practice, not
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
- Duplicate `task` keys: surfaced, since they double-count totals.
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
