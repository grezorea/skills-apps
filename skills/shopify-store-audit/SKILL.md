---
name: shopify-store-audit
description: Audit a Shopify products CSV export (Products > Export) offline for catalogue quality — missing/short descriptions, missing images, zero or invalid prices, missing SEO title/description, draft/archived products, negative inventory, duplicate SKUs — with an explainable score and a fix list. Use when the user exports a Shopify catalogue and asks what is wrong, incomplete or not ready to sell. Read-only on the export file; it never connects to the store, never changes products, and never invents prices, stock or copy.
license: Non-commercial use and distribution with attribution to Grezorea; selling is not permitted. See LICENSE.md.
---

# Shopify Store Audit

Turn a raw Shopify products export into a prioritised, honest fix list a
store owner can actually work through.

## When to use

- A store owner exports products and asks "what needs fixing?"
- Before a launch, migration or ad campaign: is the catalogue complete?
- Checking a supplier/dropshipping import before publishing it.

## Workflow

1. **Get the export.** Shopify admin → Products → Export → CSV. Confirm
   the user owns the store or has the owner's permission to review it.
   The file stays local; nothing is uploaded anywhere.
2. **Run the audit** (Python 3, standard library only):
   ```bash
   python3 scripts/audit_store.py products_export.csv --out-md audit.md --out-json audit.json
   ```
   Rows are grouped by `Handle` (one product, many variant/image rows).
   Checks: title, description length, image present, variant price
   present and > 0, SEO title/description present and not overlong,
   status active, inventory not negative, duplicate SKUs, vendor/tags.
3. **Read the fix list with the owner, worst first.** Missing price or
   image on an active product outranks a missing SEO description.
   Draft/archived products are reported separately — they may be
   intentionally unpublished; ask, do not assume.
4. **Agree fixes in the store, by a human.** This skill never edits the
   store. Suggested copy must be written/approved by the owner and must
   be true for the product (no invented features, materials or reviews).
5. **Re-export and re-run** after fixes to show before/after counts.

## Human touch

- A complete catalogue is not a good store: read three product pages as a
  customer. Would you trust this enough to pay?
- Descriptions should answer the buyer's real questions (size, material,
  delivery, returns) in the owner's own voice — not keyword stuffing.
- Prices, stock and shipping promises are the owner's facts to confirm;
  flag zeros and blanks, never fill them in from imagination.

## Guardrails

- Read-only and offline: no Shopify login, no API calls, no store changes,
  no publishing. Any store edit needs the owner's explicit approval and
  is done by a human in the admin.
- Never invent prices, inventory, ratings, reviews or product claims.
- Customer/order data is out of scope: if the user shares an orders
  export by mistake, stop and ask them for the products export instead.
