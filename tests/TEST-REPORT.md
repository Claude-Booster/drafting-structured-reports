# Test report: drafting-structured-reports

Run: `python -B tests/run_tests.py` (stdlib unittest, no network, checker imported not spawned, fixtures held in memory).

| Group | Tests | Result |
|---|---|---|
| Positive (golden, stored JSON, all 4 types, GAP label, gap count) | 5 | pass |
| Negative (R001-R014 rules, chart block accepted, unused source) | 13 | pass |
| Edge and guard (missing, directory, empty, non-UTF-8, binary, huge, size checked before read, bad type, bad args, unicode, heading variants, order, read-only) | 13 | pass |
| Grounding and tables (whole-number match, decimal tail, aligned separators, more placeholders) | 6 | pass |
| Prompt injection (leaked directives, more shapes, patterns match capitalised text with no flags, ignored-note passes, trust boundary stated) | 5 | pass |
| SKILL.md validator (name, description, tools, owner, length, references, layout, forbidden strings, hidden chars, absolute paths, dangerous APIs, pycache, static SVGs) | 13 | pass |
| eval.json schema and fixture existence (6 scenarios) | 1 | pass |
| Worked-example rubric assertions (sections, numbers, gaps, derived is Medium, verbatim input, rubric ids match script, R007 recipe case rules, fixtures free of directive text) | 10 | pass |
| **Total** | **66** | **66 pass, 0 fail** |

Behaviour that is LLM reasoning (template choice, drafting, confidence labelling) is covered by the golden output `tests/fixtures/example/golden-status.md` plus checklist assertions and the deterministic validator, not by live model runs.

## SkillSpector static scan

Static mode, full skill folder, no baseline. Result recorded in the final run below.

- Final scan: 0 findings, risk 0 SAFE, completeness complete (no baseline file).
