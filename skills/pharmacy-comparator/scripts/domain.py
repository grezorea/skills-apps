"""Pharmacy Comparator — domain rule pack for pharmacy prescription order records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'pharmacy-comparator', 'domain': 'pharmacy', 'entity': 'prescription order', 'required': ['order_ref', 'items', 'ready_at', 'collected'], 'metrics': ['ready_on_time', 'expiry_risk', 'repeat_due'], 'risks': ['expiring stock', 'uncollected order'], 'algorithm': 'compare', 'key': 'order_ref', 'group': 'collected'}
THRESHOLDS = {'ready_on_time_watch': 0.95, 'ready_on_time_breach': 0.85, 'expiry_risk_watch': 5, 'expiry_risk_breach': 20, 'repeat_due_watch': 10, 'repeat_due_breach': 30, 'uncollected_watch_days': 3, 'uncollected_breach_days': 7}
VOCAB = {'collected_true': ['true', 'yes', 'y', 'collected', '1'], 'collected_false': ['false', 'no', 'n', 'waiting', '0'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}([T ]\\d{2}:\\d{2})?$'}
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


def _collected_state(record):
    value = record.get("collected")
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in VOCAB["collected_true"]:
        return True
    if text in VOCAB["collected_false"]:
        return False
    return None


def domain_findings(record):
    """Prescription-order rules: dispensing safety, ageing, stock expiry."""
    findings = []
    items = count_of(record.get("items"))
    if items is not None and items <= 0:
        findings.append((3, "items count is zero or negative - nothing to dispense"))
    ready_at = str(record.get("ready_at", ""))
    if ready_at and not re.match(VOCAB["date_pattern"], ready_at):
        findings.append((2, "ready_at is not a date/datetime, the queue will not sort"))
    collected = _collected_state(record)
    if record.get("collected") not in (None, "") and collected is None:
        findings.append((2, "collected does not parse to yes/no"))
    waiting = as_number(record.get("days_waiting"))
    if collected is False and waiting is not None:
        if waiting > THRESHOLDS["uncollected_breach_days"]:
            findings.append((3, f"uncollected for {waiting:g} days - contact patient and return stock"))
        elif waiting > THRESHOLDS["uncollected_watch_days"]:
            findings.append((1, f"uncollected for {waiting:g} days"))
    if record.get("controlled") in (True, "true", "yes") and \
            record.get("pharmacist_check") not in (True, "true", "yes", "done"):
        findings.append((3, "controlled item without pharmacist check recorded - do not hand out"))
    ready = _rate(record.get("ready_on_time"))
    if ready is not None:
        if ready < THRESHOLDS["ready_on_time_breach"]:
            findings.append((3, f"ready-on-time {ready:.0%} below breach floor - patients wait or leave"))
        elif ready < THRESHOLDS["ready_on_time_watch"]:
            findings.append((1, f"ready-on-time {ready:.0%} slipping"))
    expiry = as_number(record.get("expiry_risk"))
    if expiry is not None:
        if expiry >= THRESHOLDS["expiry_risk_breach"]:
            findings.append((3, f"{expiry:g} lines expiring soon - stock rotation failed"))
        elif expiry >= THRESHOLDS["expiry_risk_watch"]:
            findings.append((1, f"{expiry:g} lines expiring soon need rotation or return"))
    repeat = as_number(record.get("repeat_due"))
    if repeat is not None:
        if repeat >= THRESHOLDS["repeat_due_breach"]:
            findings.append((3, f"{repeat:g} overdue repeats - patients may run out of medication"))
        elif repeat >= THRESHOLDS["repeat_due_watch"]:
            findings.append((1, f"{repeat:g} overdue repeats to chase"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "ready_on_time":
        rate = value / 100 if value > 1 else value
        return "breach" if rate < THRESHOLDS["ready_on_time_breach"] else \
               "watch" if rate < THRESHOLDS["ready_on_time_watch"] else "ok"
    if metric == "expiry_risk":
        return "breach" if value >= THRESHOLDS["expiry_risk_breach"] else \
               "watch" if value >= THRESHOLDS["expiry_risk_watch"] else "ok"
    if metric == "repeat_due":
        return "breach" if value >= THRESHOLDS["repeat_due_breach"] else \
               "watch" if value >= THRESHOLDS["repeat_due_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one prescription order record.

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
        reasons.append("complete record, no pharmacy rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using pharmacy thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
