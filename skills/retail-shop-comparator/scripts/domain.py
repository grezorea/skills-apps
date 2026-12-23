"""Retail Shop Comparator — domain rule pack for retail shop product line records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'retail-shop-comparator', 'domain': 'retail shop', 'entity': 'product line', 'required': ['sku', 'category', 'stock', 'price'], 'metrics': ['sell_through', 'stock_cover_days', 'margin'], 'risks': ['dead stock', 'price label mismatch'], 'algorithm': 'compare', 'key': 'sku', 'group': 'category'}
THRESHOLDS = {'sell_through_watch': 0.3, 'sell_through_breach': 0.1, 'cover_watch_days': 90, 'cover_breach_days': 180, 'cover_low_watch_days': 7, 'margin_watch': 0.1, 'margin_breach': 0.0}
VOCAB = {'categories': ['grocery', 'apparel', 'electronics', 'home', 'beauty', 'toys', 'sports', 'other']}
# Algorithm-specific weights: the compare task values these signals differently
# from sibling tasks, so scores/severities are not interchangeable.
WEIGHTS = {'completeness': 40, 'metrics': 40, 'risk': 20}
TASK_PROFILE = {'decision': 'key-based diff; unkeyed rows reported, never matched by guess', 'contract': ['added', 'removed', 'changed', 'unchanged'], 'checkpoint': 'reviewer confirms removals are real, not export gaps'}


def is_blank(value):
    return value in (None, "", [], {})


def missing_fields(record):
    """Required fields that are absent/blank. Never invents a value."""
    if not isinstance(record, dict):
        return list(SPEC["required"])
    return [f for f in SPEC["required"] if is_blank(record.get(f))]


def as_number(value):
    """float(value) for real numbers/numeric strings, else None (bool excluded)."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip().replace(",", ""))
        except ValueError:
            return None
    return None


def count_of(value):
    """Count for list-or-number fields (e.g. documents received/missing)."""
    if isinstance(value, list):
        return len(value)
    number = as_number(value)
    return int(number) if number is not None else None


def risk_hits(record):
    text = " ".join(str(v) for v in record.values()).lower() if isinstance(record, dict) else ""
    return [risk for risk in SPEC["risks"] if risk in text]


def _rate(value):
    number = as_number(value)
    if number is None:
        return None
    return number / 100 if abs(number) > 1 else number


def domain_findings(record):
    """Product-line rules: stock/price integrity, cover, margin, labels."""
    findings = []
    stock = as_number(record.get("stock"))
    if stock is not None and stock < 0:
        findings.append((3, "stock is negative - till or export defect, recount before trading"))
    price = as_number(record.get("price"))
    if price is not None and price <= 0:
        findings.append((3, "price is zero or negative on a listed line"))
    label = as_number(record.get("label_price"))
    if label is not None and price is not None and abs(label - price) > 0.005:
        findings.append((3, f"label price {label:g} differs from till price {price:g} - fix before trading"))
    category = str(record.get("category", "")).strip().lower()
    if category and category not in VOCAB["categories"]:
        findings.append((1, f"unknown category '{category}' - range reporting will misfile it"))
    sell_through = _rate(record.get("sell_through"))
    if sell_through is not None:
        if stock == 0 and sell_through > 0:
            findings.append((2, "zero stock with positive sell-through - inventory inconsistency"))
        elif stock and stock > 0 and sell_through < THRESHOLDS["sell_through_breach"]:
            findings.append((3, f"sell-through {sell_through:.0%} with stock on hand - dead capital"))
        elif sell_through < THRESHOLDS["sell_through_watch"]:
            findings.append((1, f"sell-through {sell_through:.0%} below watch level"))
    cover = as_number(record.get("stock_cover_days"))
    if cover is not None and stock:
        if cover > THRESHOLDS["cover_breach_days"]:
            findings.append((3, f"{cover:g} days of cover - cash tied up in stock"))
        elif cover > THRESHOLDS["cover_watch_days"]:
            findings.append((1, f"{cover:g} days of cover above watch level"))
        elif 0 < cover < THRESHOLDS["cover_low_watch_days"]:
            findings.append((1, f"only {cover:g} days of cover - stockout risk, reorder"))
    margin = _rate(record.get("margin"))
    if margin is not None:
        if margin < THRESHOLDS["margin_breach"]:
            findings.append((3, f"margin {margin:.0%} - selling at a loss"))
        elif margin < THRESHOLDS["margin_watch"]:
            findings.append((1, f"margin {margin:.0%} below watch level - pricing decision needed"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "sell_through":
        rate = value / 100 if abs(value) > 1 else value
        return "breach" if rate < THRESHOLDS["sell_through_breach"] else \
               "watch" if rate < THRESHOLDS["sell_through_watch"] else "ok"
    if metric == "stock_cover_days":
        return "breach" if value > THRESHOLDS["cover_breach_days"] else \
               "watch" if (value > THRESHOLDS["cover_watch_days"] or
               0 < value < THRESHOLDS["cover_low_watch_days"]) else "ok"
    if metric == "margin":
        rate = value / 100 if abs(value) > 1 else value
        return "breach" if rate < THRESHOLDS["margin_breach"] else \
               "watch" if rate < THRESHOLDS["margin_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one product line record.

    0 clean, 1 watch, 2 at risk, 3 blocked. Reasons are explainable strings
    a human can act on; missing data raises severity, it is never filled in.
    """
    if not isinstance(record, dict):
        return 3, ["record is not an object"]
    severity, reasons = 0, []
    missing = missing_fields(record)
    if missing:
        severity = max(severity, 2)
        reasons.append("missing required: " + ", ".join(missing))
    for level, reason in domain_findings(record):
        severity = max(severity, level)
        reasons.append(reason)
    for risk in risk_hits(record):
        severity = max(severity, 2)
        reasons.append("risk phrase present: " + risk)
    if not reasons:
        reasons.append("complete record, no retail shop rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using retail shop thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
