"""Logistics And Fleet Comparator — domain rule pack for logistics and fleet shipment records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'logistics-fleet-comparator', 'domain': 'logistics and fleet', 'entity': 'shipment', 'required': ['shipment_id', 'origin', 'destination', 'eta'], 'metrics': ['on_time_rate', 'cost_per_km', 'damage_claims'], 'risks': ['delayed eta', 'missing pod'], 'algorithm': 'compare', 'key': 'shipment_id', 'group': 'destination'}
THRESHOLDS = {'on_time_watch': 0.95, 'on_time_breach': 0.85, 'cost_per_km_watch': 2.5, 'cost_per_km_breach': 5.0, 'damage_watch': 1, 'damage_breach': 3}
VOCAB = {'statuses': ['booked', 'collected', 'in-transit', 'out-for-delivery', 'delivered', 'returned'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}([T ]\\d{2}:\\d{2})?$'}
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
    return number / 100 if number > 1 else number


def domain_findings(record):
    """Shipment rules: lane sanity, POD gate, lateness, lane economics."""
    findings = []
    eta = str(record.get("eta", ""))
    if eta and not re.match(VOCAB["date_pattern"], eta):
        findings.append((2, "eta is not a date/datetime, the board will not sort"))
    origin = str(record.get("origin", "")).strip().lower()
    destination = str(record.get("destination", "")).strip().lower()
    if origin and destination and origin == destination:
        findings.append((2, "origin equals destination - booking defect, not a lane"))
    status = str(record.get("status", "")).strip().lower()
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown status '{status}'"))
    if status == "delivered" and record.get("pod") not in \
            (True, "true", "yes", "signed", "recorded"):
        findings.append((3, "delivered without proof of delivery - cannot invoice or defend the delivery"))
    days_late = as_number(record.get("days_late"))
    if days_late is not None and days_late > 0 and status not in \
            ("delivered", "returned"):
        level = 3 if days_late >= 3 else 1
        findings.append((level, f"{days_late:g} day(s) late and not delivered - customer needs a revised ETA"))
    on_time = _rate(record.get("on_time_rate"))
    if on_time is not None:
        if on_time < THRESHOLDS["on_time_breach"]:
            findings.append((3, f"on-time rate {on_time:.0%} below breach floor"))
        elif on_time < THRESHOLDS["on_time_watch"]:
            findings.append((1, f"on-time rate {on_time:.0%} slipping"))
    cost = as_number(record.get("cost_per_km"))
    if cost is not None:
        if cost < 0:
            findings.append((2, "cost_per_km is negative - export defect"))
        elif cost > THRESHOLDS["cost_per_km_breach"]:
            findings.append((3, f"cost per km {cost:g} beyond breach - lane loses money at current rates"))
        elif cost > THRESHOLDS["cost_per_km_watch"]:
            findings.append((1, f"cost per km {cost:g} above watch level"))
    damage = as_number(record.get("damage_claims"))
    if damage is not None:
        if damage >= THRESHOLDS["damage_breach"]:
            findings.append((3, f"{damage:g} damage claims - handling problem, not luck"))
        elif damage >= THRESHOLDS["damage_watch"]:
            findings.append((1, f"{damage:g} damage claim(s) to review"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "on_time_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate < THRESHOLDS["on_time_breach"] else \
               "watch" if rate < THRESHOLDS["on_time_watch"] else "ok"
    if metric == "cost_per_km":
        return "breach" if value > THRESHOLDS["cost_per_km_breach"] else \
               "watch" if value > THRESHOLDS["cost_per_km_watch"] else "ok"
    if metric == "damage_claims":
        return "breach" if value >= THRESHOLDS["damage_breach"] else \
               "watch" if value >= THRESHOLDS["damage_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one shipment record.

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
        reasons.append("complete record, no logistics and fleet rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using logistics and fleet thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
