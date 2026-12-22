# Pharmacy Comparator

Compare two record sets and explain differences for a pharmacy (prescription order records: order_ref, items, ready_at, collected), tracking ready_on_time, expiry_risk, repeat_due and watching expiring stock / uncollected order. Use when a pharmacy team needs this comparator done from exported records. Offline, approval-gated, never invents missing data.

Run: `python3 scripts/tool.py examples/input.json` · Tests: `python3 -m unittest discover -s tests`

Provenance: original Grezorea, clean-room. Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
