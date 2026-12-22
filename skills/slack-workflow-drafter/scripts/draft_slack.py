#!/usr/bin/env python3
"""Slack message/workflow drafter. Stdlib only. DRAFTS ONLY.

Never posts or connects to Slack. Output status is always a draft;
without a named approver it is BLOCKED. Mass mentions are flagged and
secret-looking values are redacted from every output.
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

SECRET_RE = re.compile(r"(?i)\b(api[_-]?key|secret|password|token)\b\s*[:=]\s*\S+")
MASS_MENTIONS = ("@channel", "@here", "@everyone")


def redact(text: str) -> str:
    return SECRET_RE.sub(lambda m: f"{m.group(1)}=[REDACTED]", text or "")


def draft(brief: dict) -> dict:
    warnings = []
    channel = (brief.get("channel") or "").strip()
    message = redact((brief.get("message") or "").strip())
    steps = [redact(str(s)) for s in brief.get("steps", [])]
    approver = (brief.get("approver") or "").strip()
    owner = (brief.get("owner") or "").strip()
    if not channel:
        warnings.append("No channel named - confirm the exact destination before approval.")
    elif not channel.startswith(("#", "@")):
        warnings.append(f"Channel '{channel}' does not start with # - check it is the right destination.")
    if not message and not steps:
        warnings.append("Brief has neither a message nor workflow steps.")
    if not owner:
        warnings.append("No owner named - who runs/pauses this?")
    if not approver:
        warnings.append("No approver named - draft is BLOCKED until a person approves it.")
    for mention in MASS_MENTIONS:
        if mention in message:
            warnings.append(f"Mass mention {mention} interrupts everyone; approver must explicitly confirm it.")
    if SECRET_RE.search(brief.get("message") or ""):
        warnings.append("Secret-looking value was redacted from the draft; keep secrets out of Slack entirely.")
    if len(message) > 1200:
        warnings.append(f"Message is {len(message)} chars; consider a short post plus a linked doc.")
    status = "DRAFT - NOT POSTED, approval required" if approver else "BLOCKED - approver required, NOT POSTED"
    blocks = []
    if message:
        blocks.append({"type": "section",
                       "text": {"type": "mrkdwn", "text": message}})
    if steps:
        blocks.append({"type": "section", "text": {"type": "mrkdwn",
                       "text": "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))}})
    return {"status": status, "channel": channel,
            "purpose": brief.get("purpose", ""), "audience": brief.get("audience", ""),
            "owner": owner, "approver": approver, "trigger": brief.get("trigger"),
            "message_draft": message, "steps": steps,
            "block_kit_draft": {"blocks": blocks}, "warnings": warnings}


def to_markdown(d: dict) -> str:
    lines = ["# Slack draft", "", f"**Status:** {d['status']}",
             f"**Channel:** {d['channel'] or '(not set)'}",
             f"**Purpose:** {d['purpose'] or '(not set)'}",
             f"**Audience:** {d['audience'] or '(not set)'}",
             f"**Owner:** {d['owner'] or '(not set)'}  |  **Approver:** {d['approver'] or '(not set)'}"]
    if d["trigger"]:
        lines.append(f"**Trigger:** {d['trigger'].get('type', '')} - {d['trigger'].get('detail', '')}")
    lines.append("")
    if d["warnings"]:
        lines += ["## Warnings - resolve before approval", ""]
        lines += [f"- {w}" for w in d["warnings"]] + [""]
    if d["message_draft"]:
        lines += ["## Message draft (exact text for approval)", "", d["message_draft"], ""]
    if d["steps"]:
        lines += ["## Workflow steps", ""]
        lines += [f"{i}. {s}" for i, s in enumerate(d["steps"], 1)] + [""]
    lines += ["## Approval gate", "",
              "A human approves the exact text, channel and timing, then posts/builds it in Slack.",
              "Any change to wording or channel needs fresh approval. This tool sent nothing."]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Draft a Slack message/workflow (never posts).")
    ap.add_argument("brief", help="JSON brief file")
    ap.add_argument("--out-md"); ap.add_argument("--out-json")
    args = ap.parse_args(argv)
    d = draft(json.loads(Path(args.brief).read_text()))
    md = to_markdown(d)
    if args.out_md: Path(args.out_md).write_text(md + "\n")
    if args.out_json: Path(args.out_json).write_text(json.dumps(d, indent=2) + "\n")
    if not args.out_md and not args.out_json: print(md)
    else: print(d["status"], f"({len(d['warnings'])} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
