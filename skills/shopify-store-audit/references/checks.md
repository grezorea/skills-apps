# Checks and scoring

Score starts at 100 per product; deductions are listed per product so the
number is always explainable. Store score = mean of product scores.

| Check | Deduction | Why it matters |
|---|---|---|
| No title | 25 | Cannot be sold or found |
| No description | 20 | Buyer cannot decide; SEO/AI search has nothing to quote |
| Description under 120 chars | 8 | Probably too thin to answer buyer questions |
| No image | 20 | Listings without images rarely convert |
| Variant price missing/zero/invalid | 20 | Cannot be bought at a real price |
| Status not active (draft/archived) | 10 | Not sellable right now — confirm it is intentional |
| No SEO title | 5 | Search result title falls back to product title |
| No SEO description | 5 | Search snippet is auto-generated |
| SEO title over 70 chars | 3 | Likely truncated in results |
| Negative inventory | 10 | Overselling risk / data error |
| Duplicate SKU | 10 | Fulfilment and reporting confusion |
| No vendor | 3 | Filtering/reporting gaps |
| No tags | 3 | Collections and search filters suffer |

Thresholds are heuristics for triage, not Shopify rules. The fix list,
with counts, matters more than the score.
