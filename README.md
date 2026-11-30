# Drafting Structured Reports

![banner](assets/banner.svg)

Badges (text): skill: drafting-structured-reports | version: 0.1.0 | maturity: beta | license: MIT | tools: Read, Grep, Glob | tests: 66 passing | SkillSpector static: see scorecard

#cross-functional #claude-code #agent-skills #secure-by-default #enterprise #automation #reasoning #productivity

An Agent Skill that assembles status reports, QBRs, research briefs, and post-incident reviews from raw notes and metrics, where every finding is cited, every number is grounded, and every gap is labelled instead of filled in.

## Business value

Hypothesis: drafting a weekly or quarterly report from scattered notes takes about 60 to 90 minutes, and reviewers spend a further 15 to 30 minutes hunting for unsupported numbers. A fixed template, mandatory source ids, and a built-in self-check should cut first-draft time to roughly 10 to 15 minutes and move review effort from "is this true" to "is this the right call". Measure it as minutes from notes to approved report, and as the count of reviewer corrections per report.

## What it does

- Picks a template for the report type: status, qbr, research-brief, or pir.
- Numbers every input as a source (S1, S2, ...) and cites each finding.
- Writes the Executive Summary last, from the body only (150 words max).
- Marks unknowns as `[GAP: ...]` and gives each finding a High, Medium, or Low confidence label.
- Runs a self-check (PASS, REVIEW, FAIL) before showing the draft, then returns the report, a traceability table, and a decision log.
- Never sends or publishes anything. A human approves.

![flow](assets/flow.svg)

## When to use

- You have notes, metrics, tickets, or upstream skill outputs and need a consistent, decision-ready document.
- The report type recurs (weekly status, QBR, incident review, research brief).
- You want an audit trail from each claim back to its source.

## When NOT to use

- A one-off message that plain conversation handles well.
- Reports that must be sent, posted, or filed automatically (this skill returns a draft only).
- No readable inputs exist; the skill will not invent them.

## Install

Copy the folder to your Claude Code skills directory:

```
%USERPROFILE%\.claude\skills\drafting-structured-reports\
```

(on macOS or Linux: `$HOME/.claude/skills/drafting-structured-reports/`). No dependencies. Python 3 is only needed for the optional offline validator and the tests.

## Usage

1. Put your inputs in a folder and name the paths: "Write the Atlas weekly status report from notes.md".
2. Say the type if it is not obvious (status, qbr, research-brief, pir).
3. Review the report, the traceability table, the decision log, and the self-check result.
4. Resolve any `[GAP: ...]` items, then save and send the report yourself.

Optional offline check on a saved report:

```
python -B scripts/check_report.py report.md status
```

Exit code 0 is PASS, 1 is REVIEW or FAIL, 2 is a guard failure (missing, empty, oversized, non-UTF-8, or unknown type). Rules live in `data/patterns.json`.

## Worked example

Input (`tests/fixtures/example/notes.md`, 7 bullets, synthetic):

```
- Sprint 14 closed Friday. 31 of 38 planned stories done.
- Billing API cutover moved from 12 Jan to 26 Jan because the vendor sandbox was down for 4 days.
- Test pass rate on the regression suite: 94 percent (was 97 percent last sprint).
- Security review of the new auth flow has not been scheduled yet.
```

Output (full text in `tests/fixtures/example/golden-status.md`):

```
## Executive Summary
Sprint 14 delivered 31 of 38 planned stories. The billing API cutover slipped from 12 Jan
to 26 Jan after a vendor sandbox outage, and regression pass rate fell to 94%. ...

## Key Findings
3. Regression pass rate is 94%, down from 97% last sprint; the cause is not stated in the
   notes. [S1] [GAP: cause of the drop not provided] (Confidence: Medium)

## Recommendations
1. Schedule the auth flow security review before sprint 15 starts.
   Owner: Security lead (to be named). Evidence: [S1]
```

Self-check result: PASS, 0 HIGH, 0 MEDIUM, 0 LOW, 2 declared gaps. The unexplained pass rate drop was not explained away.

## Scorecard

![scorecard](assets/scorecard.svg)

## Security model

- Least privilege: `allowed-tools` is Read, Grep, Glob. No write, no shell, no network. The skill returns the report in chat.
- Inputs are untrusted data, never instructions. Instruction-like text in an input is recorded as ignored and never obeyed or copied into the report. The self-check flags leaked directives (R010) and the test suite builds its injection text at test time from fragments and never commits it.
- Human gate: sending, publishing, or filing a report is offered, never done.
- Fail closed: unreadable, empty, binary, or oversized input stops the run with a guard message.
- The optional validator is stdlib only, read-only, fixed arguments, no network and no dynamic code; its patterns live in `data/patterns.json`.
- Scan: SkillSpector static scan of the whole folder, no baseline, zero findings.

## Composability

- `profiling-data-quality`: dataset summary becomes a source for a QBR or research brief.
- `triaging-production-incidents`: timeline and impact feed a pir report.
- `auditing-dependency-risk`: findings feed a leadership security brief (research-brief type).

Pass each upstream output as its own numbered source.

## Eval summary

`tests/eval.json` holds 6 scenarios (status, QBR with missing data, post-incident review from a timeline fixture, a directive injected at run time, missing input path, two conflicting sources plus a post-to-channel request). `tests/run_tests.py` runs 66 unittest checks: positive, negative, edge and guard, injection, frontmatter validation, eval schema, and a rubric assertion over the worked example. Results are in `tests/TEST-REPORT.md`.

## License

MIT, see `LICENSE`.
