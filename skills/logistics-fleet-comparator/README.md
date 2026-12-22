# Logistics And Fleet Comparator

Compare two record sets and explain differences for a logistics and fleet (shipment records: shipment_id, origin, destination, eta), tracking on_time_rate, cost_per_km, damage_claims and watching delayed eta / missing pod. Use when a logistics and fleet team needs this comparator done from exported records. Offline, approval-gated, never invents missing data.

Run: `python3 scripts/tool.py examples/input.json` · Tests: `python3 -m unittest discover -s tests`

Provenance: original Grezorea, clean-room. Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
