"""Construction Contractor Comparator — domain rule pack for construction contractor site task records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'construction-comparator', 'domain': 'construction contractor', 'entity': 'site task', 'required': ['task', 'site', 'due', 'owner'], 'metrics': ['schedule_variance', 'cost_variance', 'snags_open'], 'risks': ['permit missing', 'material delay'], 'algorithm': 'compare', 'key': 'task', 'group': 'site'}
THRESHOLDS = {'schedule_watch_days': 3, 'schedule_breach_days': 10, 'cost_variance_watch': 0.05, 'cost_variance_breach': 0.15, 'snags_watch': 5, 'snags_breach': 20}
VOCAB = {'statuses': ['not-started', 'in-progress', 'blocked', 'complete', 'handed-over'], 'permit_states': ['approved', 'pending', 'missing', 'not-required'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}$'}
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
    """Site-task rules: permit gate, programme/cost variance, snags."""
    findings = []
    due = str(record.get("due", ""))
    if due and not re.match(VOCAB["date_pattern"], due):
        findings.append((2, "due is not YYYY-MM-DD, the programme will not sort"))
    status = str(record.get("status", "")).strip().lower()
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown status '{status}'"))
    permit = str(record.get("permit", "")).strip().lower()
    if permit and permit not in VOCAB["permit_states"]:
        findings.append((2, f"unknown permit state '{permit}'"))
    if status == "in-progress" and permit in ("missing", "pending"):
        findings.append((3, f"work in progress with permit {permit} - stop and regularise before continuing"))
    elif permit == "missing" and status not in ("complete", "handed-over"):
        findings.append((2, "permit missing - task cannot lawfully start"))
    schedule = as_number(record.get("schedule_variance"))
    if schedule is not None:
        if schedule > THRESHOLDS["schedule_breach_days"]:
            findings.append((3, f"{schedule:g} days behind programme - successors must be re-sequenced"))
        elif schedule > THRESHOLDS["schedule_watch_days"]:
            findings.append((1, f"{schedule:g} days behind programme"))
    cost = _rate(record.get("cost_variance"))
    if cost is not None:
        if cost > THRESHOLDS["cost_variance_breach"]:
            findings.append((3, f"cost overrun {cost:.0%} - valuation no longer covers the work"))
        elif cost > THRESHOLDS["cost_variance_watch"]:
            findings.append((1, f"cost overrun {cost:.0%} above watch level"))
    snags = as_number(record.get("snags_open"))
    if snags is not None:
        if snags < 0:
            findings.append((2, "snags_open is negative - export defect"))
        elif status in ("complete", "handed-over") and snags > 0:
            findings.append((3, f"marked {status} with {snags:g} snags still open"))
        elif snags >= THRESHOLDS["snags_breach"]:
            findings.append((3, f"{snags:g} open snags - handover quality is not credible"))
        elif snags >= THRESHOLDS["snags_watch"]:
            findings.append((1, f"{snags:g} open snags need owners and dates"))
    if status == "blocked" and not str(record.get("blocker", "")).strip():
        findings.append((2, "blocked without a recorded blocker reason - cannot escalate"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "schedule_variance":
        return "breach" if value > THRESHOLDS["schedule_breach_days"] else \
               "watch" if value > THRESHOLDS["schedule_watch_days"] else "ok"
    if metric == "cost_variance":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > THRESHOLDS["cost_variance_breach"] else \
               "watch" if rate > THRESHOLDS["cost_variance_watch"] else "ok"
    if metric == "snags_open":
        return "breach" if value >= THRESHOLDS["snags_breach"] else \
               "watch" if value >= THRESHOLDS["snags_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one site task record.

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
        reasons.append("complete record, no construction contractor rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using construction contractor thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
