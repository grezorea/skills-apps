# Method — Retail Shop Validator

## What this skill does
It validate records and list every defect for a retail shop. Shelf cash sits in stock: slow sell-through with months of cover is dead capital, while a label price that disagrees with the till price is a trust and compliance failure. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
sku, category, stock, price; metrics sell_through, stock_cover_days, margin are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every product line record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: dead stock; price label mismatch),
3 blocked (a hard retail shop rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `stock_sanity` — stock must be a non-negative count; negative stock is a till/export defect.
2. `price_sanity` — price must be positive on a listed product line.
3. `label_price_match` — label_price differing from price must be fixed before trading.
4. `sell_through_band` — sell-through below breach floor with stock on hand is dead capital.
5. `stock_cover_band` — cover beyond breach days ties up cash; cover under a week risks stockout.
6. `margin_band` — negative margin sells at a loss; margin under watch needs a pricing decision.
7. `zero_stock_selling` — zero stock with positive sell-through is an inventory inconsistency.
8. `category_vocabulary` — category outside the known set breaks range reporting.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `sell_through_watch` = 0.3
- `sell_through_breach` = 0.1
- `cover_watch_days` = 90
- `cover_breach_days` = 180
- `cover_low_watch_days` = 7
- `margin_watch` = 0.1
- `margin_breach` = 0.0
These are starting points from common retail shop practice, not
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
- Duplicate `sku` keys: surfaced, since they double-count totals.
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
