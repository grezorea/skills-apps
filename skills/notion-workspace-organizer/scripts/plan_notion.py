#!/usr/bin/env python3
"""Notion workspace organiser - PLAN ONLY. Stdlib only, offline.

Reads an exported page list (CSV/JSON). Never connects to Notion and
never moves/renames/deletes anything; every proposed action is marked
approval-required for a human to apply.
"""
from __future__ import annotations
import argparse, csv, io, json, sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path


def norm(title: str) -> str:
    return " ".join((title or "").strip().lower().split())


def parse_date(value: str):
    try:
        return date.fromisoformat((value or "").strip()[:10])
    except ValueError:
        return None


def analyse(pages: list[dict], reference: date, stale_days: int = 180,
            max_depth: int = 4) -> dict:
    titles = [norm(p.get("title", "")) for p in pages]
    title_set = set(titles)
    dupes = {t: n for t, n in Counter(titles).items() if t and n > 1}
    by_title = {}
    for p in pages:
        by_title.setdefault(norm(p.get("title", "")), p)

    def depth_and_cycle(page):
        depth, seen, cur = 0, set(), page
        while True:
            parent = norm(cur.get("parent", ""))
            if not parent or parent not in by_title:
                return depth, False
            if parent in seen:
                return depth, True
            seen.add(parent); depth += 1; cur = by_title[parent]
            if depth > 50:
                return depth, True

    orphans, untitled, stale, deep, cycles, no_owner = [], [], [], [], [], []
    for p in pages:
        title = (p.get("title") or "").strip()
        parent = (p.get("parent") or "").strip()
        if not title or norm(title) == "untitled":
            untitled.append(title or "(blank title)")
        if parent and norm(parent) not in title_set:
            orphans.append({"title": title, "parent": parent})
        edited = parse_date(p.get("last_edited", ""))
        if edited and (reference - edited).days > stale_days:
            stale.append({"title": title, "last_edited": edited.isoformat(),
                          "days_stale": (reference - edited).days})
        d, cycle = depth_and_cycle(p)
        if cycle:
            cycles.append(title)
        elif d > max_depth:
            deep.append({"title": title, "depth": d})
        if not (p.get("owner") or "").strip():
            no_owner.append(title)
    actions = []
    for t, n in sorted(dupes.items()):
        actions.append(f"Review {n} pages titled '{t}': keep one canonical page, link or archive the rest.")
    for o in orphans:
        actions.append(f"Re-home orphan '{o['title']}' (parent '{o['parent']}' not in export) or confirm the parent exists.")
    for s in stale:
        actions.append(f"Ask the owner of stale page '{s['title']}' (last edited {s['last_edited']}): update, archive, or keep as record.")
    for t in untitled:
        actions.append(f"Rename or archive untitled page '{t}'.")
    for d in deep:
        actions.append(f"Flatten '{d['title']}' (depth {d['depth']} > {max_depth}) or convert its branch to a database.")
    for t in cycles:
        actions.append(f"Fix parent cycle involving '{t}' before any moves.")
    return {"pages": len(pages), "reference_date": reference.isoformat(),
            "stale_days": stale_days, "max_depth": max_depth,
            "duplicates": dupes, "orphans": orphans, "untitled": untitled,
            "stale": stale, "deep": deep, "cycles": cycles,
            "no_owner": no_owner,
            "proposed_actions": [{"action": a, "approval_required": True,
                                  "applied": False} for a in actions]}


def to_markdown(report: dict) -> str:
    lines = ["# Notion reorganisation plan (plan-only)", "",
             f"Pages analysed: {report['pages']}  |  Reference date: {report['reference_date']}",
             "", "Nothing has been moved, renamed or deleted. Every action below",
             "needs the workspace owner's approval and is applied by a human in Notion.", "",
             "## Findings", "",
             f"- Duplicate titles: {len(report['duplicates'])}",
             f"- Orphan pages: {len(report['orphans'])}",
             f"- Untitled pages: {len(report['untitled'])}",
             f"- Stale pages (>{report['stale_days']} days): {len(report['stale'])}",
             f"- Pages deeper than {report['max_depth']}: {len(report['deep'])}",
             f"- Parent cycles: {len(report['cycles'])}",
             f"- Pages with no owner listed: {len(report['no_owner'])}", "",
             "## Proposed actions (approval required for each)", ""]
    if report["proposed_actions"]:
        lines += [f"- [ ] {a['action']}" for a in report["proposed_actions"]]
    else:
        lines.append("No issues found in this export. Keep the review habit going.")
    return "\n".join(lines)


def load_pages(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        data = json.loads(text)
        return data if isinstance(data, list) else data.get("pages", [])
    return list(csv.DictReader(io.StringIO(text)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Plan-only Notion cleanup analysis (offline).")
    ap.add_argument("pages_file", help="CSV or JSON page list: title,parent,last_edited,owner")
    ap.add_argument("--stale-days", type=int, default=180)
    ap.add_argument("--max-depth", type=int, default=4)
    ap.add_argument("--reference-date", help="YYYY-MM-DD (default: today)")
    ap.add_argument("--out-md"); ap.add_argument("--out-json")
    args = ap.parse_args(argv)
    reference = parse_date(args.reference_date) if args.reference_date else date.today()
    if reference is None:
        ap.error("--reference-date must be YYYY-MM-DD")
    report = analyse(load_pages(Path(args.pages_file)), reference,
                     args.stale_days, args.max_depth)
    md = to_markdown(report)
    if args.out_md: Path(args.out_md).write_text(md + "\n")
    if args.out_json: Path(args.out_json).write_text(json.dumps(report, indent=2) + "\n")
    if not args.out_md and not args.out_json: print(md)
    else: print(f"{report['pages']} pages, {len(report['proposed_actions'])} proposed action(s), none applied")
    return 0


if __name__ == "__main__":
    sys.exit(main())
