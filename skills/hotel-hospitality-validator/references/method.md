# Method — Hotel And Hospitality Validator

## What this skill does
It validate records and list every defect for a hotel and hospitality. A room-night is perishable and overselling is a guest-facing failure: occupancy above 100%, unacknowledged special requests and zero-rate confirmed stays each break the stay before it starts. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
booking_ref, room_type, check_in, nights; metrics occupancy, adr, cancellation_rate are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every guest stay record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: overbooking; special request missed),
3 blocked (a hard hotel and hospitality rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `check_in_format` — check_in must be YYYY-MM-DD so arrivals sort and dedupe.
2. `nights_sanity` — nights must be a positive whole number within a sane stay length.
3. `room_type_vocabulary` — room_type must be a known inventory category, not free text.
4. `status_vocabulary` — status must be confirmed/checked-in/checked-out/cancelled/no-show.
5. `occupancy_ceiling` — occupancy above 100% means more stays sold than rooms exist.
6. `cancellation_band` — cancellation rate beyond breach means the forecast cannot be trusted.
7. `adr_sanity` — a confirmed stay with adr zero or negative is a rate-loading defect.
8. `special_request_ack` — special requests recorded but not acknowledged will be missed at check-in.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `occupancy_ceiling` = 1.0
- `occupancy_floor` = 0.4
- `cancellation_watch` = 0.1
- `cancellation_breach` = 0.25
- `nights_max_sane` = 90
These are starting points from common hotel and hospitality practice, not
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
- Duplicate `booking_ref` keys: surfaced, since they double-count totals.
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
