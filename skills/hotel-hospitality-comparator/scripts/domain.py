"""Hotel And Hospitality Comparator — domain rule pack for hotel and hospitality guest stay records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'hotel-hospitality-comparator', 'domain': 'hotel and hospitality', 'entity': 'guest stay', 'required': ['booking_ref', 'room_type', 'check_in', 'nights'], 'metrics': ['occupancy', 'adr', 'cancellation_rate'], 'risks': ['overbooking', 'special request missed'], 'algorithm': 'compare', 'key': 'booking_ref', 'group': 'room_type'}
THRESHOLDS = {'occupancy_ceiling': 1.0, 'occupancy_floor': 0.4, 'cancellation_watch': 0.1, 'cancellation_breach': 0.25, 'nights_max_sane': 90}
VOCAB = {'room_types': ['single', 'double', 'twin', 'family', 'suite', 'accessible'], 'statuses': ['confirmed', 'checked-in', 'checked-out', 'cancelled', 'no-show'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}$'}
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
    """Guest-stay rules: inventory ceiling, rate sanity, request handling."""
    findings = []
    check_in = str(record.get("check_in", ""))
    if check_in and not re.match(VOCAB["date_pattern"], check_in):
        findings.append((2, "check_in is not YYYY-MM-DD, arrivals will not sort"))
    nights = as_number(record.get("nights"))
    if nights is not None:
        if nights <= 0 or nights != int(nights):
            findings.append((2, "nights must be a positive whole number"))
        elif nights > THRESHOLDS["nights_max_sane"]:
            findings.append((1, f"{nights:g}-night stay - verify this is not a data error"))
    room_type = str(record.get("room_type", "")).strip().lower()
    if room_type and room_type not in VOCAB["room_types"]:
        findings.append((2, f"unknown room_type '{room_type}' - inventory cannot be allocated"))
    status = str(record.get("status", "")).strip().lower()
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown status '{status}'"))
    occupancy = _rate(record.get("occupancy"))
    if occupancy is not None:
        if occupancy > THRESHOLDS["occupancy_ceiling"]:
            findings.append((3, f"occupancy {occupancy:.0%} - more stays sold than rooms exist"))
        elif occupancy < THRESHOLDS["occupancy_floor"]:
            findings.append((1, f"occupancy {occupancy:.0%} below floor - rate or channel action needed"))
    cancellation = _rate(record.get("cancellation_rate"))
    if cancellation is not None:
        if cancellation > THRESHOLDS["cancellation_breach"]:
            findings.append((3, f"cancellation rate {cancellation:.0%} - forecast cannot be trusted"))
        elif cancellation > THRESHOLDS["cancellation_watch"]:
            findings.append((1, f"cancellation rate {cancellation:.0%} above watch level"))
    adr = as_number(record.get("adr"))
    if adr is not None and status in ("confirmed", "checked-in", "") and adr <= 0:
        findings.append((3, "confirmed stay with adr zero or negative - rate-loading defect"))
    requests = record.get("special_requests")
    if requests not in (None, "", []) and \
            record.get("request_ack") not in (True, "true", "yes", "acknowledged"):
        findings.append((2, "special requests recorded but not acknowledged - will be missed at check-in"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "occupancy":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > THRESHOLDS["occupancy_ceiling"] else \
               "watch" if rate < THRESHOLDS["occupancy_floor"] else "ok"
    if metric == "adr":
        return "breach" if value <= 0 else "ok"
    if metric == "cancellation_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > THRESHOLDS["cancellation_breach"] else \
               "watch" if rate > THRESHOLDS["cancellation_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one guest stay record.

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
        reasons.append("complete record, no hotel and hospitality rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using hotel and hospitality thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
