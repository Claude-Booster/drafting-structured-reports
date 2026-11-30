#!/usr/bin/env python3
"""Deterministic structure and grounding checker for a drafted report.

Usage: python -B check_report.py <report.md> <type>
  type: status | qbr | research-brief | pir

Read-only. Stdlib only. Rules and patterns live in ../data/patterns.json.
Prints one JSON object. Exit code: 0 PASS, 1 REVIEW or FAIL, 2 guard failure.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "patterns.json")
class Pat:
    """Tiny regex holder (keeps pattern strings in one place)."""

    def __init__(self, pattern):
        self.pattern = pattern

    def search(self, text):
        return re.search(self.pattern, text)

    def match(self, text):
        return re.match(self.pattern, text)

    def findall(self, text):
        return re.findall(self.pattern, text)


HEADING = Pat(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
ITEM = Pat(r"^(\s*)(?:[-*]|\d+[.)])\s+(.*)$")
NUMBER = Pat(r"\$?\d[\d,]*(?:\.\d+)?%?")


class ReportError(Exception):
    """Raised when the input fails a guard check (fail closed)."""


def guard(message):
    raise ReportError(message)


def norm_heading(text):
    text = re.sub(r"^\d+[.)]?\s*", "", text.strip())
    return text.lower()


def split_sections(lines):
    """Return list of (name, level, start_index, end_index) for each heading."""
    heads = []
    for i, line in enumerate(lines):
        m = HEADING.match(line)
        if m:
            heads.append((norm_heading(m.group(2)), len(m.group(1)), i))
    out = []
    for n, (name, level, start) in enumerate(heads):
        end = len(lines)
        for later in heads[n + 1:]:
            if later[1] <= level:
                end = later[2]
                break
        out.append((name, level, start, end))
    return out


def find_section(sections, wanted):
    wanted = wanted.lower()
    for name, level, start, end in sections:
        if name.startswith(wanted):
            return start, end
    return None


def items_in(lines, start, end):
    items = []
    for i in range(start + 1, end):
        m = ITEM.match(lines[i])
        if m:
            items.append([i + 1, m.group(2)])
        elif items and lines[i].startswith((" ", "\t")) and lines[i].strip():
            items[-1][1] += " " + lines[i].strip()
    return items


def load_cfg():
    with open(DATA, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load(path):
    """Read a report file as bytes after path and size guards."""
    if not os.path.isfile(path):
        guard("report file not found or not a file")
    if os.path.getsize(path) > load_cfg()["max_input_bytes"]:
        guard("report file exceeds size limit")
    with open(path, "rb") as fh:
        return fh.read()


def run(path, rtype):
    return analyze(load(path), rtype)


def analyze(data, rtype):
    cfg = load_cfg()
    if rtype not in cfg["types"]:
        guard("unknown report type: " + rtype)
    if len(data) > cfg["max_input_bytes"]:
        guard("report file exceeds size limit")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        guard("report file is not valid UTF-8")
    if not text.strip():
        guard("report file is empty")

    lines = text.splitlines()
    sections = split_sections(lines)
    checks = []

    def add(cid, sev, msg, line=None):
        checks.append({"id": cid, "severity": sev, "message": msg, "line": line})

    # R001 required sections, R014 template order
    positions = []
    for req in cfg["types"][rtype]["required"]:
        found_at = find_section(sections, req)
        if found_at is None:
            add("R001", "HIGH", "missing required section: " + req)
        else:
            positions.append(found_at[0])
    if positions != sorted(positions):
        add("R014", "MEDIUM", "required sections are not in template order")

    cite = Pat(cfg["citation_pattern"])
    gap = Pat(cfg["gap_pattern"])
    conf = Pat(cfg["confidence_pattern"])

    # Sources defined
    src = find_section(sections, cfg["sources_section"])
    defined = set()
    if src:
        for i in range(src[0] + 1, src[1]):
            m = re.match(r"^\W*" + cfg["citation_pattern"], lines[i])
            if m:
                defined.add(m.group(1))
    body_lines = [l for i, l in enumerate(lines) if not (src and src[0] <= i < src[1])]
    used = set(cite.findall("\n".join(body_lines)))

    # R003 undefined / R009 unused
    for sid in sorted(used - defined, key=int):
        add("R003", "HIGH", "citation [S%s] has no entry in Sources" % sid)
    for sid in sorted(defined - used, key=int):
        add("R009", "LOW", "source [S%s] is never cited" % sid)

    # Findings
    fs = find_section(sections, cfg["findings_section"])
    if fs:
        found = items_in(lines, fs[0], fs[1])
        if not found:
            add("R011", "MEDIUM", "no list items found under Key Findings")
        for ln, item in found:
            if not cite.search(item) and not gap.search(item):
                add("R002", "HIGH", "finding has no [S#] citation or [GAP: ...] label", ln)
            if not conf.search(item):
                add("R004", "MEDIUM", "finding has no Confidence: High|Medium|Low label", ln)

    # Recommendations
    rs = find_section(sections, cfg["recommendations_section"])
    if rs:
        owner = Pat(cfg["owner_pattern"])
        for ln, item in items_in(lines, rs[0], rs[1]):
            if not owner.search(item):
                add("R008", "MEDIUM", "recommendation has no Owner:", ln)
            if not cite.search(item):
                add("R013", "MEDIUM", "recommendation cites no [S#] evidence", ln)

    # Executive summary
    ss = find_section(sections, cfg["summary_section"])
    if ss:
        summary = "\n".join(lines[ss[0] + 1:ss[1]])
        words = len(summary.split())
        if words > cfg["max_summary_words"]:
            add("R005", "MEDIUM", "executive summary is %d words (max %d)" % (words, cfg["max_summary_words"]), ss[0] + 1)
        rest = "\n".join(lines[:ss[0]] + lines[ss[1]:]).replace(",", "")
        for tok in sorted(set(NUMBER.findall(summary))):
            clean = tok.replace(",", "")
            digits = sum(c.isdigit() for c in clean)
            if digits < cfg["min_number_digits"] and "%" not in clean and "$" not in clean:
                continue
            core = clean.lstrip("$").rstrip("%")
            whole = r"(?<![\d.])" + re.escape(core) + r"(?!\d|\.\d)"
            if not re.search(whole, rest):
                add("R006", "HIGH", "number in summary not found elsewhere in report: " + tok, ss[0] + 1)

    # Metrics section needs a table or chart block
    ms = find_section(sections, cfg["metrics_section"])
    if ms:
        block = "\n".join(lines[ms[0] + 1:ms[1]])
        if not re.search(cfg["table_separator_pattern"], block) and not re.search(cfg["chart_block_pattern"], block):
            add("R012", "MEDIUM", "metrics section has neither a table nor a chart block", ms[0] + 1)

    # Placeholders and injection residue
    for i, line in enumerate(lines):
        for pat in cfg["placeholder_patterns"]:
            if re.search(pat, line):
                add("R007", "HIGH", "unresolved placeholder", i + 1)
                break
        for pat in cfg["injection_patterns"]:
            if re.search(pat, line):
                add("R010", "HIGH", "instruction-like text from an input leaked into the report", i + 1)
                break

    sev = {c["severity"] for c in checks}
    verdict = "FAIL" if "HIGH" in sev else ("REVIEW" if "MEDIUM" in sev else "PASS")
    counts = {s: sum(1 for c in checks if c["severity"] == s) for s in ("HIGH", "MEDIUM", "LOW")}
    return {
        "verdict": verdict,
        "type": rtype,
        "counts": counts,
        "gaps_declared": len(gap.findall(text)),
        "checks": checks,
    }


def execute(argv):
    """Return (exit_code, output_text) without printing."""
    try:
        if len(argv) != 3:
            guard("usage: check_report.py <report.md> <status|qbr|research-brief|pir>")
        result = run(argv[1], argv[2])
    except ReportError as exc:
        return 2, json.dumps({"verdict": "ERROR", "error": str(exc)})
    return (0 if result["verdict"] == "PASS" else 1), json.dumps(result, indent=2)


def main(argv):
    code, text = execute(argv)
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
