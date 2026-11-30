# Report templates

Use second-level headings exactly as named. Order matters. Every template ends with Gaps and Assumptions, then Sources.

## Shared rules

- Findings: numbered list. Each item = one claim, then `[S#]`, then `(Confidence: High|Medium|Low)`. Add `[GAP: ...]` when a part of the claim is unsupported.
- Recommendations: numbered list. Each item = action, `Owner: <role or name>`, `Evidence: [S#]`. If no owner is known write `Owner: unassigned (decision needed)`.
- Sources: one line per source, starting with `[S#]`, then path or origin and a short description.
- Executive Summary: 150 words max, written last, 3 parts: outcome, what changed or matters, decision or ask. Only numbers that appear in the body.

## status

Executive Summary / Key Findings / Risks and Blockers / Recommendations / Gaps and Assumptions / Sources

Use for weekly or sprint updates. Key Findings cover progress against plan, schedule movement, spend or capacity. Risks list each with likelihood words only if the input gives them.

## qbr

Executive Summary / Key Findings / Metrics and Charts / Risks and Blockers / Recommendations / Gaps and Assumptions / Sources

Metrics and Charts must contain a markdown table (header separator line) or a chart block:

````
```chart
type: bar
title: Tickets closed per month
x: Jan, Feb, Mar
y: 120, 134, 151
source: [S2]
```
````

Charts are specifications for the user's charting tool; never draw values that are not in a source. Show prior-period comparison only if the input has it.

## research-brief

Executive Summary / Key Findings / Evidence / Recommendations / Gaps and Assumptions / Sources

Evidence lists the supporting excerpts or data points, each with `[S#]`. Use for security risk briefs: group findings by severity in the findings list and state the source tool and scan date in Sources.

## pir (post-incident review)

Executive Summary / Impact / Timeline / Key Findings / Recommendations / Gaps and Assumptions / Sources

Impact: who, what, how long, with sourced numbers. Timeline: a table of time, event, `[S#]`. Key Findings: root cause and contributing factors, each with confidence; a cause stated as fact needs a primary source, otherwise Medium or Low and called a hypothesis. Blameless wording: name systems and roles, not individuals. Recommendations are action items with owners.
