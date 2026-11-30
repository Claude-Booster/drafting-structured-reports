# Worked example: status report

Request: "Write the Atlas status report from notes.md." Type chosen: status (named in the request). The full input and the exact output are fixtures: `tests/fixtures/example/notes.md` and `tests/fixtures/example/golden-status.md`.

## Input (S1, 7 bullets, synthetic, copied verbatim)

- Sprint 14 closed Friday. 31 of 38 planned stories done.
- Billing API cutover moved from 12 Jan to 26 Jan because the vendor sandbox was down for 4 days.
- Cloud spend: 41200 USD for the month against a 45000 USD budget.
- Test pass rate on the regression suite: 94 percent (was 97 percent last sprint).
- Two engineers on leave in sprint 15, capacity drops by roughly one third.
- Security review of the new auth flow has not been scheduled yet.
- Customer pilot: 3 of 5 pilot accounts migrated, no named feedback yet.

## Output (abridged)

Executive Summary (written last, 55 words): sprint 14 delivered 31 of 38 stories; cutover slipped to 26 Jan; pass rate 94%; spend 41200 USD within budget; decision needed on the auth security review.

Key Findings, each cited and labelled:

3. Regression pass rate is 94%, down from 97% last sprint; the cause is not stated in the notes. [S1] [GAP: cause of the drop not provided] (Confidence: Medium)

Recommendations, each with owner and evidence:

1. Schedule the auth flow security review before sprint 15 starts. Owner: Security lead (to be named). Evidence: [S1]

## Traceability

| Finding | Source | Note |
|---|---|---|
| F1 delivery 31 of 38 (82%) | S1 bullet 1 | 82% derived by the skill from 31 and 38, so Confidence Medium |
| F3 pass rate 94% | S1 bullet 4 | cause not given, GAP raised |
| F5 pilot 3 of 5 | S1 bullet 7 | no feedback, no sentiment claim made |

## Decision log

- Template: status (named in the request).
- Not claimed: reason for the pass rate drop, pilot sentiment, whether the cutover date is final.
- Self-check: PASS, 0 HIGH, 0 MEDIUM, 0 LOW (same result as `scripts/check_report.py`).
- Human gate: report returned as draft; sending to the steering group left to the user.
