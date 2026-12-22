---
name: slack-workflow-drafter
description: Draft a Slack message and a Slack Workflow Builder-style workflow spec (trigger, steps, owner, approver) from a short JSON brief, with approval gates — output is a draft for a human to review and post/build themselves. Use when the user wants a Slack announcement, standup/reminder workflow, intake form flow or channel process drafted. Approval-gated by design — it never posts to Slack, never connects to a workspace, flags mass mentions (@channel/@here/@everyone), and redacts secret-looking values from drafts.
license: Non-commercial use and distribution with attribution to Grezorea; selling is not permitted. See LICENSE.md.
---

# Slack Workflow Drafter

Draft first, human approves, human posts. This skill produces the words
and the workflow spec; it has no Slack access and sends nothing.

## When to use

- Drafting a channel announcement, reminder or standup prompt.
- Designing a Workflow Builder flow (intake form, approval request,
  onboarding checklist) before building it in Slack.
- Turning a messy process idea into steps with an owner and approver.

## Workflow

1. **Write the brief** (see `examples/brief.json`): `channel`, `purpose`,
   `audience`, `message` or `steps`, `owner`, `approver`, and for a
   workflow a `trigger` (schedule / keyword / form / reaction).
   Confirm the exact channel — similarly named channels are a classic
   wrong-audience accident.
2. **Generate the draft:**
   ```bash
   python3 scripts/draft_slack.py brief.json --out-md draft.md --out-json draft.json
   ```
   Output: a message draft, a Block Kit-style JSON draft, a workflow
   spec, warnings, and a status line. Status is always
   `DRAFT - NOT POSTED`; without a named approver it is
   `BLOCKED - approver required`.
3. **Review the warnings.** Mass mentions, secret-looking values
   (redacted in the draft), missing owner/approver, and overlong
   messages are flagged. Fix the brief, not just the output.
4. **Approval gate:** show the exact final text, channel and timing to
   the approver. Only after explicit approval does a human post it or
   build the workflow in Slack. Any wording/channel change re-opens
   approval.
5. **After posting,** record where/when it went and who approved, so the
   next announcement does not re-litigate the process.

## Human touch

- Write like a colleague, not a broadcast system: one clear ask, who it
  is for, by when, and where to reply (thread vs DM vs form).
- Respect time zones and focus time; a reminder nobody needs trains
  people to ignore the channel.
- Thank people by name when the workflow completes — automation should
  make the team feel more human, not less.

## Guardrails

- **Never posts, schedules or connects to Slack.** Drafts only; a human
  with workspace access does the posting after approval.
- Mass mentions (`@channel`, `@here`, `@everyone`) need explicit approver
  confirmation — they interrupt everyone, including people on leave.
- No secrets, passwords, tokens or personal data in drafts; the tool
  redacts secret-looking values, but the real fix is keeping them out.
- Do not draft deceptive messages (fake urgency, impersonation, hidden
  monitoring of colleagues). If a workflow collects responses, say who
  sees them and why.
