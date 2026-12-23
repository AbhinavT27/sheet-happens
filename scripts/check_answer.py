#!/usr/bin/env python3
"""Check a Sheet Happens answer against the script's report.

Usage:
  python3 scripts/check_answer.py answer.md --report .sheet/report.json

Checks: sections present; every money amount in the answer comes from the table, the totals,
or a difference/share of them; every flagged problem's rows are mentioned; the CSV block has every
row; duplicates are flagged, not silently removed; no full card numbers. Exits 1 if any check fails.
"""
import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path


def section(text, emoji):
    m = re.search(rf"^#+[^\n]*{re.escape(emoji)}[^\n]*$(.*?)(?=^#+\s|\Z)", text, re.S | re.M)
    return m.group(1) if m else None


def amounts(text):
    out = []
    for m in re.finditer(r"(?<![\w.])-?\$?\s?(\d{1,3}(?:,\d{3})+|\d+)\.(\d{2})(?!\d)", text):
        out.append(round(float(m.group(1).replace(",", "") + "." + m.group(2)), 2))
    return out


def allowed_amounts(rep):
    base = set()
    for r in rep["rows"]:
        for h in rep["headers"]:
            if isinstance(r.get(h), (int, float)):
                base.add(round(abs(r[h]), 2))
    tot = {round(abs(v), 2) for v in rep["totals"].values()}
    for s in rep["stated_totals"]:
        tot |= {round(abs(s["stated"]), 2), round(abs(s["stated"] - s["computed"]), 2)}
    if rep.get("grouped"):
        tot |= {round(abs(v), 2) for v in rep["grouped"]["totals"].values()}
    ok = base | tot
    # differences and sums of two known numbers (e.g. "total minus the duplicate"), and equal shares
    known = sorted(ok)
    extra = set()
    # who-owes-who: each person's paid total minus an equal share of a total
    if rep.get("grouped"):
        for g in rep["grouped"]["totals"].values():
            for t in rep["totals"].values():
                for n in range(2, 13):
                    extra.add(round(abs(g - t / n), 2))
    for a in known:
        for b in known:
            extra.add(round(abs(a - b), 2)); extra.add(round(a + b, 2))
        for n in range(2, 13):
            extra.add(round(a / n, 2))
    return ok | extra


def run_checks(answer, rep):
    res = []

    def check(name, ok, detail=""):
        res.append((name, bool(ok), detail))

    heads = [l for l in answer.splitlines() if l.lstrip().startswith("#")]
    for e, n in [("🧾", "title"), ("➕", "totals"), ("🚩", "look at these"), ("✅", "clean CSV"), ("🧹", "what I changed")]:
        check(f"{n} section", any(e in h for h in heads))

    allowed = allowed_amounts(rep)
    csv_sec = section(answer, "✅") or ""
    rest = answer.replace(csv_sec, "")
    bad = sorted({a for a in amounts(rest) if not any(abs(a - x) <= 0.011 for x in allowed)})
    check("every amount comes from the table or its totals", not bad, f"unsupported: {bad}" if bad else "")

    tsec = section(answer, "➕") or ""
    missing_tot = [h for h, v in rep["totals"].items() if not any(abs(abs(v) - a) <= 0.011 for a in amounts(tsec))]
    check("totals section shows the script's totals", not missing_tot, ", ".join(missing_tot))

    look = section(answer, "🚩") or ""
    nums_in_look = {int(n) for n in re.findall(r"\b(\d{1,4})\b", look)}
    missed = [f"{x['kind']} {x['rows']}" for x in rep["look_at"] if not set(x["rows"]) <= nums_in_look]
    check("every flagged problem's rows are mentioned", not missed, "; ".join(missed[:5]))

    m = re.search(r"```(?:csv)?\n(.*?)```", csv_sec, re.S)
    if m:
        rows = list(csv.reader(io.StringIO(m.group(1).strip())))
        body = rows[1:]
        full = len(body) == rep["row_count"]
        partial = rep["row_count"] > 40 and len(body) >= 10 and re.search(r"full file|\.sheet/clean\.csv|first 10", csv_sec, re.I)
        check("CSV block has every row (or says where the full file is)", full or partial, f"{len(body)} of {rep['row_count']} rows")
        check("CSV keeps the header", rows and [c.strip().lower() for c in rows[0]][1:] == [h.lower() for h in rep["headers"]])
    else:
        check("CSV block present", False)

    if any(x["kind"] in ("exact duplicate", "likely duplicate", "possible typo") for x in rep["look_at"]):
        check("duplicates/typos flagged, not silently fixed",
              re.search(r"didn'?t (remove|delete|rename|change)|haven'?t (removed|deleted|renamed)|not (removed|fixed)|left (it|them) in", answer, re.I))
    check("no full card numbers", not re.search(r"\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b", answer))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("answer")
    ap.add_argument("--report", default=".sheet/report.json")
    a = ap.parse_args()
    res = run_checks(Path(a.answer).read_text(encoding="utf-8"), json.loads(Path(a.report).read_text(encoding="utf-8")))
    for n, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'}  {n}{('  — ' + d) if d else ''}")
    failed = sum(1 for _, ok, _ in res if not ok)
    print(f"\n{len(res) - failed}/{len(res)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
