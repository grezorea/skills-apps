# shopify-store-audit

Audit a Shopify products CSV export offline: missing descriptions,
images, prices, SEO fields, draft products, negative inventory,
duplicate SKUs. Explainable score + Markdown/JSON fix list. Python 3
standard library only; never connects to a store.

```bash
python3 scripts/audit_store.py products_export.csv --out-md audit.md --out-json audit.json
python3 scripts/audit_store.py examples/sample-products.csv
python3 -m unittest discover -s tests -v
```

## License

Non-commercial use and distribution only — do not sell this skill.
Attribution required: **Grezorea**. See LICENSE.md.

## Source and clean-room redesign

Redesigned, inspired by public e-commerce / Shopify store-audit skill types; original implementation.
Clean-room: only the public behaviour/interface/purpose of that skill
category was studied. All code, wording and examples here are original
Grezorea work — no third-party code, text or assets were copied, and no
restricted-license material was used.

## Version

- v1.0.0 (2026-12-22): first verified release in batch 2026-12-22.
  Working stdlib CLI, tests, examples and references included.
