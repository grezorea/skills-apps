---
name: hotel-hospitality-comparator
description: Hotel And Hospitality Comparator — compare two record sets and explain differences for a hotel and hospitality (guest stay records: booking_ref, room_type, check_in, nights), tracking occupancy, adr, cancellation_rate and watching overbooking / special request missed. Use when a hotel and hospitality team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Hotel And Hospitality Comparator

A room-night is perishable and overselling is a guest-facing failure: occupancy above 100%, unacknowledged special requests and zero-rate confirmed stays each break the stay before it starts. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of guest stay records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   booking_ref, room_type, check_in, nights. Metrics read when present:
   occupancy, adr, cancellation_rate.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   hotel and hospitality rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (hotel and hospitality)
- `check_in_format`: check_in must be YYYY-MM-DD so arrivals sort and dedupe.
- `nights_sanity`: nights must be a positive whole number within a sane stay length.
- `room_type_vocabulary`: room_type must be a known inventory category, not free text.
- `status_vocabulary`: status must be confirmed/checked-in/checked-out/cancelled/no-show.
- `occupancy_ceiling`: occupancy above 100% means more stays sold than rooms exist.
- `cancellation_band`: cancellation rate beyond breach means the forecast cannot be trusted.
- `adr_sanity`: a confirmed stay with adr zero or negative is a rate-loading defect.
- `special_request_ack`: special requests recorded but not acknowledged will be missed at check-in.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `booking_ref` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
