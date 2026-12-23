# Method — Logistics And Fleet Validator

## What this skill does
It validate records and list every defect for a logistics and fleet. Freight margin leaks through late ETAs, cost per kilometre and damage: a delivered shipment without proof of delivery cannot be invoiced or defended. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
shipment_id, origin, destination, eta; metrics on_time_rate, cost_per_km, damage_claims are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every shipment record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: delayed eta; missing pod),
3 blocked (a hard logistics and fleet rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `eta_format` — eta must be YYYY-MM-DD (optional HH:MM) so the board sorts by arrival.
2. `lane_sanity` — origin equal to destination is a booking defect, not a lane.
3. `status_vocabulary` — status must be booked/collected/in-transit/out-for-delivery/delivered/returned.
4. `pod_gate` — delivered without proof of delivery recorded blocks invoicing.
5. `late_not_delivered` — days_late above zero while not delivered needs a revised ETA to the customer.
6. `on_time_band` — on-time rate below breach floor breaks the service promise.
7. `cost_per_km_band` — cost per km beyond breach means the lane loses money at current rates.
8. `damage_band` — damage claims beyond breach point at handling, not luck.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `on_time_watch` = 0.95
- `on_time_breach` = 0.85
- `cost_per_km_watch` = 2.5
- `cost_per_km_breach` = 5.0
- `damage_watch` = 1
- `damage_breach` = 3
These are starting points from common logistics and fleet practice, not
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
- Duplicate `shipment_id` keys: surfaced, since they double-count totals.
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
