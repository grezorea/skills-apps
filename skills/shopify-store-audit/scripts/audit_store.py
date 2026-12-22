#!/usr/bin/env python3
"""Shopify products-export audit. Stdlib only, offline, read-only.

Groups CSV rows by Handle. Never connects to a store and never invents
prices, stock or copy: missing stays missing and is reported.
"""
from __future__ import annotations
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

DEDUCTIONS = {"no-title": 25, "no-description": 20, "thin-description": 8,
              "no-image": 20, "bad-price": 20, "not-active": 10,
              "no-seo-title": 5, "no-seo-description": 5, "long-seo-title": 3,
              "negative-inventory": 10, "duplicate-sku": 10,
              "no-vendor": 3, "no-tags": 3}


def strip_html(text: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", text or "").split())


def audit_rows(rows: list[dict]) -> dict:
    products: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        handle = (row.get("Handle") or "").strip()
        if handle:
            products[handle].append(row)
    sku_counts = Counter((r.get("Variant SKU") or "").strip()
                         for rs in products.values() for r in rs
                         if (r.get("Variant SKU") or "").strip())
    results = []
    for handle, rs in sorted(products.items()):
        first = next((r for r in rs if (r.get("Title") or "").strip()), rs[0])
        issues = []
        def flag(rule, detail):
            issues.append({"rule": rule, "detail": detail,
                           "deduction": DEDUCTIONS[rule]})
        title = (first.get("Title") or "").strip()
        if not title: flag("no-title", "product has no title")
        desc = strip_html(first.get("Body (HTML)") or "")
        if not desc: flag("no-description", "no product description")
        elif len(desc) < 120: flag("thin-description", f"description is {len(desc)} chars (<120)")
        if not any((r.get("Image Src") or "").strip() for r in rs):
            flag("no-image", "no product image")
        prices = [(r.get("Variant Price") or "").strip() for r in rs
                  if (r.get("Variant Price") or "").strip() or (r.get("Variant SKU") or "").strip()]
        bad = []
        for p in prices:
            try:
                if float(p) <= 0: bad.append(p)
            except ValueError:
                bad.append(p)
        if not prices or bad:
            flag("bad-price", f"variant price missing/zero/invalid: {bad or 'none set'}")
        status = (first.get("Status") or "").strip().lower()
        if status and status != "active":
            flag("not-active", f"status is {status} (confirm this is intentional)")
        seo_title = (first.get("SEO Title") or "").strip()
        if not seo_title: flag("no-seo-title", "no SEO title")
        elif len(seo_title) > 70: flag("long-seo-title", f"SEO title is {len(seo_title)} chars (>70)")
        if not (first.get("SEO Description") or "").strip():
            flag("no-seo-description", "no SEO description")
        for r in rs:
            qty = (r.get("Variant Inventory Qty") or "").strip()
            try:
                if qty and float(qty) < 0:
                    flag("negative-inventory", f"inventory qty {qty} for SKU {r.get('Variant SKU') or '?'}")
                    break
            except ValueError:
                pass
        dupes = sorted({(r.get("Variant SKU") or "").strip() for r in rs
                        if sku_counts[(r.get("Variant SKU") or "").strip()] > 1
                        and (r.get("Variant SKU") or "").strip()})
        if dupes: flag("duplicate-sku", f"SKU(s) used more than once: {', '.join(dupes)}")
        if not (first.get("Vendor") or "").strip(): flag("no-vendor", "no vendor")
        if not (first.get("Tags") or "").strip(): flag("no-tags", "no tags")
        score = max(0, 100 - sum(i["deduction"] for i in issues))
        results.append({"handle": handle, "title": title, "status": status or "unknown",
                        "variants": len(rs), "score": score, "issues": issues})
    issue_counts = Counter(i["rule"] for p in results for i in p["issues"])
    store_score = round(sum(p["score"] for p in results) / len(results), 1) if results else 0
    return {"products": len(results), "store_score": store_score,
            "issue_counts": dict(issue_counts.most_common()), "results": results}


def to_markdown(report: dict) -> str:
    lines = ["# Shopify catalogue audit", "",
             f"Products: {report['products']}  |  Store score (mean, explainable): {report['store_score']}/100",
             "", "Read-only audit of the export file. No store changes were made.", ""]
    if report["issue_counts"]:
        lines += ["## Fix first (by how many products are affected)", ""]
        lines += [f"- **{rule}**: {n} product(s)" for rule, n in report["issue_counts"].items()] + [""]
    lines += ["## Products, worst first", ""]
    for p in sorted(report["results"], key=lambda x: x["score"]):
        lines.append(f"### {p['title'] or p['handle']} (`{p['handle']}`) — {p['score']}/100, status {p['status']}")
        lines += [f"- [ ] {i['detail']} (-{i['deduction']})" for i in p["issues"]] or ["- No issues found."]
        lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Audit a Shopify products CSV export (offline, read-only).")
    ap.add_argument("csv_file")
    ap.add_argument("--out-md"); ap.add_argument("--out-json")
    args = ap.parse_args(argv)
    text = Path(args.csv_file).read_text(encoding="utf-8-sig", errors="replace")
    rows = list(csv.DictReader(io.StringIO(text)))
    if not rows or "Handle" not in (rows[0] or {}):
        print("error: this does not look like a Shopify products export (no Handle column)", file=sys.stderr)
        return 2
    report = audit_rows(rows)
    md = to_markdown(report)
    if args.out_md: Path(args.out_md).write_text(md + "\n")
    if args.out_json: Path(args.out_json).write_text(json.dumps(report, indent=2) + "\n")
    if not args.out_md and not args.out_json: print(md)
    else: print(f"{report['products']} products, store score {report['store_score']}/100, "
                f"issues: {report['issue_counts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
