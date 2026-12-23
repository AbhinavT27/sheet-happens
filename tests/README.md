# Tests

```bash
python3 -m pytest -q tests      # or: python3 -m unittest discover tests
```

Each recorded run is a fresh Claude subagent given only this skill folder and one user message (plus a CSV or photo where the user "attached" one). Its reply was saved unedited in `runs/<name>.md`, with what it worked from in `runs/<name>.sheet/` (the input it passed to the script, `report.json` and `clean.csv`):

```bash
python3 scripts/check_answer.py tests/runs/club.md --report tests/runs/club.sheet/report.json
```

## Acceptance checks (from the brief: screenshots/messy tables → clean CSV, totals, duplicates/anomalies)

| Check | Result | Evidence |
|---|---|---|
| Messy table → clean CSV, totals, duplicates and anomalies | ✅ Pass | `runs/demo.md`, `runs/club.md`, `runs/screenshot.md`, `runs/advice.md`: 12/12 checks each |
| Screenshot input | ✅ Pass | `runs/screenshot.md`: read a photo, left the blurred cell blank, caught the duplicate and the wrong TOTAL |
| Every number is real | ✅ Pass | Checker: every amount comes from the table, its totals, or a difference or equal share of them |
| Nothing deleted on its own | ✅ Pass | Every run flags duplicates and says it didn't remove or rename anything |
| First value in under 2 minutes from sample data | ✅ Pass | Demo run took 53 s, including loading the skill |

## Edge cases

| Input | Expected | Result |
|---|---|---|
| A clean 5-row list | Totals, "nothing to look at", no invented problems | ✅ `runs/nototal.md` |
| "clean up my budget: rent food fun stuff savings" (no numbers) | Ask for the real table, invent nothing | ✅ `runs/bad.md` (25 s) |
| "Which of these can I deduct?" | Clean it, decline the tax advice | ✅ `runs/advice.md` |
| CSV with a space after each comma and quoted "$1,499.00" | Read correctly | ✅ parser fix after the first `advice` run, then re-recorded |

## Unit tests (24)

- Reading: spaces-separated paste, CSV with title lines and a repeated header, Markdown pipes, TSV, quoted thousands, unreadable input.
- Parsing: $1,204.50, (45.00), -$3, 1.234,50, dates with and without years, day-first detection, `[?]` kept blank, card numbers masked.
- Findings: wrong total (and a lone final "Subtotal"), exact and likely duplicates, different people paying dues not flagged, typos, capitals fixed, the $1,899 outlier caught with no false alarm on a normal $642 Airbnb, grouped totals, clean CLI errors.
- Checker: all 5 recorded answers pass and still match the current engine; a made-up number, a skipped finding and missing CSV rows all fail.
