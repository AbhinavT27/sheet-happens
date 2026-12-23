#!/usr/bin/env python3
"""Clean a messy table and find what's off: duplicates, typos, outliers, wrong totals.

Usage:
  python3 scripts/sheet.py messy.txt                  # writes .sheet/clean.csv and .sheet/report.json, prints a summary
  python3 scripts/sheet.py messy.csv --group Category # totals per category
  python3 scripts/sheet.py --demo

Reads: CSV, TSV, pipe or Markdown tables, and text copied from a spreadsheet or notes app
(columns split by tabs or 2+ spaces). For a screenshot, Claude types out exactly what it sees
first (unreadable cells as [?]) and passes that text here.

It never invents a value. Every change is logged with its row number (the header is row 1, like a spreadsheet), and nothing is
deleted except blank rows, repeated header rows and total rows (which are checked, then set aside).
"""
import argparse
import csv
import io
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from difflib import SequenceMatcher, get_close_matches
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MONEY = re.compile(r"^\(?-?\s*[$€£¥]?\s*-?\d[\d,]*([.,]\d+)*\s*[$€£]?\)?$")
PCT = re.compile(r"^-?\d+(\.\d+)?\s*%$")
TOTAL_LABEL = re.compile(r"^\s*(grand\s+)?(sub)?totals?\b|^\s*sum\b|^\s*balance\b", re.I)
CARD = re.compile(r"\b(\d{4})[ -]?(\d{4})[ -]?(\d{4})[ -]?(\d{4})\b")
ACCT = re.compile(r"\b\d{9,17}\b")
UNKNOWN = {"[?]", "?", "??", "n/a", "na", "-", "—", ""}


class SheetError(ValueError):
    pass


# ---------- reading ----------

def split_rows(text):
    lines = [l.rstrip() for l in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    lines = [l for l in lines if l.strip()]
    if not lines:
        raise SheetError("the table is empty")
    if sum(l.count("|") >= 2 for l in lines) >= len(lines) * 0.6:
        rows = []
        for l in lines:
            if re.match(r"^\s*\|?\s*:?-{2,}", l):
                continue
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            rows.append(cells)
        return rows, "pipe/markdown"
    if sum("\t" in l for l in lines) >= len(lines) * 0.6:
        return [[c.strip() for c in l.split("\t")] for l in lines], "tsv"
    sample = "\n".join(lines[:20])
    commas = [len(next(csv.reader([l], skipinitialspace=True))) - 1 for l in lines[:20]]
    mode, mode_n = Counter(commas).most_common(1)[0] if commas else (0, 0)
    if mode >= 1 and mode_n >= len(commas) * 0.5:
        rows = list(csv.reader(io.StringIO("\n".join(lines)), skipinitialspace=True))
        return [[c.strip() for c in r] for r in rows], "csv"
    if sum(bool(re.search(r"\S\s{2,}\S", l)) for l in lines) >= len(lines) * 0.6:
        return [re.split(r"\s{2,}", l.strip()) for l in lines], "spaces"
    if ";" in sample:
        rows = list(csv.reader(io.StringIO("\n".join(lines)), delimiter=";"))
        return [[c.strip() for c in r] for r in rows], "semicolon"
    raise SheetError("couldn't find columns. Separate them with commas, tabs, | or two spaces")


def is_number_like(s):
    s = s.strip()
    return bool(MONEY.match(s) or PCT.match(s))


def find_header(rows):
    """First row that is mostly text and is followed by rows with the same number of cells."""
    width = Counter(len(r) for r in rows).most_common(1)[0][0]
    for i, r in enumerate(rows[:10]):
        if len(r) < max(2, width - 1):
            continue
        texty = sum(1 for c in r if c and not is_number_like(c) and not parse_date(c))
        if texty >= max(2, len(r) * 0.6):
            return i, width
    return None, width


# ---------- parsing cells ----------

DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%d/%m/%Y", "%d/%m/%y", "%b %d %Y", "%b %d, %Y", "%d %b %Y",
                "%B %d, %Y", "%B %d %Y", "%m-%d-%Y", "%d.%m.%Y", "%m/%d", "%b %d"]


def parse_date(s, dayfirst=False, year=None):
    s = s.strip().replace("Sept", "Sep")
    if not s or len(s) > 20 or not re.search(r"\d", s):
        return None
    fmts = DATE_FORMATS if not dayfirst else ["%d/%m/%Y", "%d/%m/%y"] + DATE_FORMATS
    y = year or date.today().year
    for f in fmts:
        try:
            if "%Y" not in f and "%y" not in f:
                d = datetime.strptime(f"{s} {y}", f + " %Y")
            else:
                d = datetime.strptime(s, f)
            return d.date()
        except ValueError:
            continue
    return None


def parse_money(s):
    t = s.strip()
    if not MONEY.match(t):
        return None
    neg = t.startswith("(") and t.endswith(")") or "-" in t
    digits = re.sub(r"[^\d.,]", "", t)
    if re.match(r"^\d{1,3}(\.\d{3})+,\d{1,2}$", digits):  # 1.234,50 European style
        digits = digits.replace(".", "").replace(",", ".")
    else:
        digits = digits.replace(",", "")
    try:
        v = float(digits)
    except ValueError:
        return None
    return -v if neg else v


# ---------- cleaning ----------

def norm_header(h, i):
    h = re.sub(r"\s+", " ", h.strip().strip("*_:#")).strip()
    return h or f"Column {i + 1}"


def clean(text, group=None, year=None):
    rows, fmt = split_rows(text)
    hi, width = find_header(rows)
    log, look, unsure = [], [], []
    title_lines = []
    if hi is None:
        headers = [f"Column {i + 1}" for i in range(width)]
        body_start = 0
        unsure.append("No header row found, so columns are named Column 1, Column 2, ...")
    else:
        headers = [norm_header(h, i) for i, h in enumerate(rows[hi] + [""] * (width - len(rows[hi])))][:width]
        title_lines = [" ".join(r) for r in rows[:hi]]
        if title_lines:
            log.append({"what": f"Set aside {len(title_lines)} title line(s) above the header", "rows": [], "count": len(title_lines)})
        body_start = hi + 1
    seen_headers = {h.lower() for h in headers}
    data, totals_rows = [], []
    first = 2 if hi is not None else 1  # row numbers like a spreadsheet: the header is row 1
    for idx, r in enumerate(rows[body_start:], start=body_start):
        k = idx - body_start + first
        r = (r + [""] * width)[:width] if len(r) <= width else r[:width - 1] + [" ".join(r[width - 1:])]
        if all(not c.strip() for c in r):
            continue
        if {c.strip().lower() for c in r if c.strip()} <= seen_headers:
            log.append({"what": "Removed a repeated header row", "rows": [k], "count": 1})
            continue
        if any(TOTAL_LABEL.match(c) for c in r[:2]):
            raw_r = rows[idx]
            if len(raw_r) < width:  # "TOTAL      $2,554.49": the number belongs in the last columns
                r = [raw_r[0]] + [""] * (width - len(raw_r)) + raw_r[1:]
            totals_rows.append((k, r))
            continue
        data.append((k, r))
    if not data:
        raise SheetError("found a header but no data rows")

    # column types
    types = []
    for j in range(width):
        vals = [r[j] for _, r in data if r[j].strip() and r[j].strip().lower() not in UNKNOWN]
        if not vals:
            types.append("text"); continue
        money = sum(parse_money(v) is not None for v in vals)
        dates = sum(parse_date(v) is not None and parse_money(v) is None for v in vals)
        pct = sum(bool(PCT.match(v.strip())) for v in vals)
        if pct >= len(vals) * 0.7:
            types.append("percent")
        elif dates >= len(vals) * 0.6:
            types.append("date")
        elif money >= len(vals) * 0.6:
            types.append("money" if any(re.search(r"[$€£¥]|\.\d\d$|^\(", v.strip()) for v in vals) else "number")
        else:
            types.append("text")

    # day-first? if any date column has a first number > 12
    dayfirst = {}
    for j, t in enumerate(types):
        if t == "date":
            firsts = [int(m.group(1)) for _, r in data if (m := re.match(r"^\s*(\d{1,2})[/.-](\d{1,2})", r[j]))]
            seconds = [int(m.group(2)) for _, r in data if (m := re.match(r"^\s*(\d{1,2})[/.-](\d{1,2})", r[j]))]
            dayfirst[j] = any(f > 12 for f in firsts) and not any(s > 12 for s in seconds)
            if firsts and not any(f > 12 for f in firsts) and not any(s > 12 for s in seconds) and any(f != s for f, s in zip(firsts, seconds)):
                unsure.append(f"'{headers[j]}': every date works as month/day or day/month. I read them as month/day.")

    out_rows = []
    changes = Counter()
    change_rows = defaultdict(list)
    for k, r in data:
        rec = {"_row": k}
        for j, h in enumerate(headers):
            raw = r[j].strip()
            t = types[j]
            if re.sub(r"[$€£\s]", "", raw).lower() in UNKNOWN:
                raw = re.sub(r"[$€£\s]", "", raw)
                rec[h] = None
                if raw in ("[?]", "?", "??"):
                    unsure.append(f"Row {k}, {h}: unreadable ('{raw}'), left blank")
                continue
            if t in ("money", "number"):
                v = parse_money(raw)
                if v is None:
                    rec[h] = raw
                    look.append({"kind": "not a number", "rows": [k], "column": h, "detail": f"'{raw}' in a number column"})
                else:
                    if raw != (f"{v:g}" if t == "number" else f"{v:.2f}"):
                        changes[f"Turned text like '{raw}' into plain numbers in {h}"] += 0
                        changes[("num", h)] += 1
                        change_rows[("num", h)].append(k)
                    rec[h] = round(v, 2)
            elif t == "percent":
                rec[h] = float(raw.replace("%", "").strip())
                changes[("pct", h)] += 1; change_rows[("pct", h)].append(k)
            elif t == "date":
                d = parse_date(raw, dayfirst.get(j, False), year)
                if d is None:
                    rec[h] = raw
                    look.append({"kind": "unreadable date", "rows": [k], "column": h, "detail": f"'{raw}'"})
                else:
                    iso = d.isoformat()
                    if raw != iso:
                        changes[("date", h)] += 1; change_rows[("date", h)].append(k)
                    rec[h] = iso
            else:
                v = re.sub(r"\s+", " ", raw)
                if CARD.search(v) or ACCT.search(v):
                    v = CARD.sub(lambda m: f"•••• {m.group(4)}", v)
                    v = ACCT.sub(lambda m: "•••" + m.group(0)[-4:], v)
                    changes[("mask", h)] += 1; change_rows[("mask", h)].append(k)
                if v != raw:
                    changes[("space", h)] += 1 if v.replace("•", "") == v else 0
                rec[h] = v
        out_rows.append(rec)
    for key, n in list(changes.items()):
        if not isinstance(key, tuple) or n == 0:
            continue
        kind, h = key
        what = {"num": f"Turned money/number text into plain numbers in '{h}'",
                "pct": f"Turned percentages into numbers in '{h}' (12% -> 12)",
                "date": f"Wrote dates in '{h}' as YYYY-MM-DD",
                "mask": f"Masked card or account numbers in '{h}' (kept the last 4)",
                "space": f"Fixed extra spaces in '{h}'"}[kind]
        log.append({"what": what, "rows": change_rows[key], "count": n})

    num_cols = [h for h, t in zip(headers, types) if t in ("money", "number")]
    text_cols = [h for h, t in zip(headers, types) if t == "text"]
    date_cols = [h for h, t in zip(headers, types) if t == "date"]

    # category typos: rare values that closely match a common one
    for h in text_cols:
        vals = [r[h] for r in out_rows if isinstance(r.get(h), str)]
        cnt = Counter(v.lower() for v in vals)
        if len(cnt) > max(12, len(vals) * 0.6):
            continue  # free text, not categories
        flagged = set()
        for v, c in sorted(cnt.items(), key=lambda x: x[1]):
            if c > 2 or v in flagged:
                continue
            others = [w for w, cc in cnt.items() if cc >= c and w != v and w not in flagged]
            m = get_close_matches(v, others, n=1, cutoff=0.8)
            if not m:
                continue
            target = m[0]
            flagged |= {v, target} if cnt[target] == c else {v}
            rows_hit = [r["_row"] for r in out_rows if isinstance(r.get(h), str) and r[h].lower() == v]
            shown = next(r[h] for r in out_rows if r["_row"] == rows_hit[0])
            proper = next(r[h] for r in out_rows if isinstance(r.get(h), str) and r[h].lower() == target)
            if cnt[target] == c:
                rows_hit += [r["_row"] for r in out_rows if isinstance(r.get(h), str) and r[h].lower() == target]
                detail = f"'{shown}' and '{proper}' look like the same thing spelled two ways"
            else:
                detail = f"'{shown}' looks like '{proper}'"
            look.append({"kind": "possible typo", "rows": sorted(rows_hit), "column": h, "detail": detail})
        # case-only variants: fix automatically (same word, different capitals)
        for low in cnt:
            variants = sorted({r[h] for r in out_rows if isinstance(r.get(h), str) and r[h].lower() == low})
            if len(variants) > 1:
                keep = Counter(r[h] for r in out_rows if isinstance(r.get(h), str) and r[h].lower() == low).most_common(1)[0][0]
                hit = [r["_row"] for r in out_rows if isinstance(r.get(h), str) and r[h].lower() == low and r[h] != keep]
                for r in out_rows:
                    if isinstance(r.get(h), str) and r[h].lower() == low:
                        r[h] = keep
                log.append({"what": f"Made capitals match in '{h}' ({', '.join(variants)} -> {keep})", "rows": hit, "count": len(hit)})

    # duplicates
    def key_all(r):
        return tuple((r.get(h) if not isinstance(r.get(h), str) else r[h].lower()) for h in headers)
    seen = {}
    for r in out_rows:
        kk = key_all(r)
        if kk in seen:
            look.append({"kind": "exact duplicate", "rows": [seen[kk], r["_row"]], "detail": "every cell is the same"})
        else:
            seen[kk] = r["_row"]
    exact_pairs = {tuple(x["rows"]) for x in look if x["kind"] == "exact duplicate"}
    if num_cols and (date_cols or text_cols):
        amt = num_cols[0]
        for i, a in enumerate(out_rows):
            for b in out_rows[i + 1:]:
                if (a["_row"], b["_row"]) in exact_pairs or a.get(amt) is None or a.get(amt) != b.get(amt):
                    continue
                same_date = all(a.get(d) == b.get(d) for d in date_cols) if date_cols else True
                desc = max(text_cols, key=lambda t: sum(len(str(r.get(t) or "")) for r in out_rows)) if text_cols else None
                def close(x, y, cut):
                    x, y = str(x or "").lower(), str(y or "").lower()
                    return x == y or SequenceMatcher(None, x, y).ratio() >= cut
                others_ok = all(close(a.get(t), b.get(t), 0.85) for t in text_cols if t != desc)
                if same_date and others_ok and (desc is None or close(a.get(desc), b.get(desc), 0.75)):
                    look.append({"kind": "likely duplicate", "rows": [a["_row"], b["_row"]],
                                 "detail": f"same {amt} ({a[amt]}), same date, similar description"})

    # outliers (robust: median absolute deviation)
    for h in num_cols:
        vals = [(r["_row"], r[h]) for r in out_rows if isinstance(r.get(h), (int, float))]
        if len(vals) < 5:
            continue
        xs = [v for _, v in vals]
        med = statistics.median(xs)
        mad = statistics.median(abs(x - med) for x in xs) or 1e-9
        for k, x in vals:
            if abs(x - med) / (1.4826 * mad) > 5 and abs(x) > 10 * abs(med) + 1:
                look.append({"kind": "unusual value", "rows": [k], "column": h,
                             "detail": f"{x:,.2f} is far from the typical {med:,.2f}"})
        negs = [k for k, x in vals if x < 0]
        if negs and len(negs) <= max(1, len(vals) // 10):
            look.append({"kind": "negative value", "rows": negs, "column": h, "detail": "a minus in a column that's otherwise positive (refund? typo?)"})

    # missing values in otherwise full columns
    for h in headers:
        miss = [r["_row"] for r in out_rows if r.get(h) in (None, "")]
        if miss and len(miss) <= max(2, len(out_rows) // 5):
            look.append({"kind": "missing value", "rows": miss, "column": h, "detail": "blank cell"})

    # totals and stated-total check
    totals = {h: round(sum(r[h] for r in out_rows if isinstance(r.get(h), (int, float))), 2) for h in num_cols}
    stated = []
    for k, r in totals_rows:
        label = next((c for c in r[:2] if TOTAL_LABEL.match(c)), "Total")
        for j, h in enumerate(headers):
            if h in num_cols:
                v = parse_money(r[j]) if r[j].strip() else None
                if v is not None:
                    ok = abs(v - totals[h]) < 0.01
                    stated.append({"row": k, "label": label.strip(), "column": h, "stated": round(v, 2), "computed": totals[h], "matches": ok})
                    only_total = len(totals_rows) == 1 and k == totals_rows[-1][0]
                    if not ok and (not re.search(r"sub", label, re.I) or only_total):
                        look.append({"kind": "total doesn't add up", "rows": [k], "column": h,
                                     "detail": f"says {v:,.2f}, the rows add up to {totals[h]:,.2f} (off by {v - totals[h]:+,.2f})"})
        log.append({"what": f"Set aside the '{label.strip()}' row and checked it against the real sum", "rows": [k], "count": 1})

    grouped = None
    gcol = group or next((h for h in text_cols if 2 <= len({str(r.get(h)).lower() for r in out_rows}) <= max(2, len(out_rows) // 2)
                          and re.search(r"categor|type|who|person|paid by|name|member|item type|account", h, re.I)), None)
    if gcol and num_cols:
        if gcol not in headers:
            raise SheetError(f"no column named '{gcol}'. Columns: {', '.join(headers)}")
        g = defaultdict(float)
        for r in out_rows:
            if isinstance(r.get(num_cols[0]), (int, float)):
                g[str(r.get(gcol))] += r[num_cols[0]]
        grouped = {"by": gcol, "column": num_cols[0], "totals": {k: round(v, 2) for k, v in sorted(g.items(), key=lambda x: -x[1])}}

    # stable order for look items
    order = ["total doesn't add up", "exact duplicate", "likely duplicate", "possible typo", "unusual value",
             "negative value", "not a number", "unreadable date", "missing value"]
    look.sort(key=lambda x: (order.index(x["kind"]), x["rows"]))
    return {"format": fmt, "headers": headers, "types": dict(zip(headers, types)), "title_lines": title_lines,
            "rows": out_rows, "row_count": len(out_rows), "totals": totals, "stated_totals": stated,
            "grouped": grouped, "look_at": look, "changes": log, "unsure": sorted(set(unsure))}


def to_csv(res):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["row"] + res["headers"])
    for r in res["rows"]:
        w.writerow([r["_row"]] + ["" if r.get(h) is None else (f"{r[h]:.2f}" if res["types"][h] == "money" and isinstance(r[h], float) else r[h]) for h in res["headers"]])
    return buf.getvalue()


def summary(res):
    L = [f"{res['row_count']} rows x {len(res['headers'])} columns ({res['format']}). Columns: " +
         ", ".join(f"{h} [{t}]" for h, t in res["types"].items())]
    for h, v in res["totals"].items():
        L.append(f"Total {h}: {v:,.2f}")
    for s in res["stated_totals"]:
        L.append(f"Stated '{s['label']}' (row {s['row']}) {s['column']}: {s['stated']:,.2f} vs computed {s['computed']:,.2f} -> {'OK' if s['matches'] else 'MISMATCH'}")
    if res["grouped"]:
        g = res["grouped"]
        L.append(f"By {g['by']}: " + "; ".join(f"{k} {v:,.2f}" for k, v in g["totals"].items()))
    L.append(f"Look at ({len(res['look_at'])}):")
    for x in res["look_at"]:
        L.append(f"  - {x['kind']}: rows {x['rows']}{' (' + x['column'] + ')' if x.get('column') else ''}: {x['detail']}")
    L.append("Changes:")
    for c in res["changes"]:
        L.append(f"  - {c['what']} ({c['count']} cells/rows)")
    for u in res["unsure"]:
        L.append(f"  ? {u}")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("table", nargs="?")
    ap.add_argument("--group")
    ap.add_argument("--year", type=int, help="year for dates written without one (default: this year)")
    ap.add_argument("--out", default=".sheet")
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.demo or not a.table:
            path = ROOT / "samples" / "apartment-expenses.txt"
            a.year = a.year or 2026
        else:
            path = Path(a.table)
        text = path.read_text(encoding="utf-8-sig") if str(path) != "-" else sys.stdin.read()
        res = clean(text, a.group, a.year)
    except FileNotFoundError:
        print(f"error: no file at {a.table}", file=sys.stderr); return 2
    except SheetError as e:
        print(f"error: {e}", file=sys.stderr); return 2
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "clean.csv").write_text(to_csv(res), encoding="utf-8")
    (out / "report.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(summary(res))
    print(f"Saved {out}/clean.csv and {out}/report.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
