# Sheet Happens 🧾

**Your spreadsheet has a typo. And a duplicate. And the total's wrong.**

A free Claude skill for messy tables: a screenshot of a spreadsheet, a list copied out of your notes app, a junky CSV export. You get a **clean CSV**, the **real totals** (by person or category too), and a short list of **what's off**: duplicate charges, typo'd categories, a total that doesn't add up, a number that's way too big. It logs every change, **never guesses a blurry number**, and never quietly deletes a row.

![Sheet Happens demo](assets/demo.gif)

## Install

Pick the one that matches how you use Claude. All three are free and take under 2 minutes. No API key, no account beyond your normal Claude login.

### Option A: Claude app or claude.ai (no coding)

1. **Download the skill:** [**sheet-happens.zip**](https://github.com/AbhinavT27/sheet-happens/raw/main/download/sheet-happens.zip)
   Use this file, not GitHub's green "Download ZIP" button. Claude needs the folder inside the ZIP to be named `sheet-happens`, and GitHub's button names it `sheet-happens-main`.
2. **Turn on file creation** (one time): **Settings → Capabilities →** turn on **Code execution and file creation** (called **Create and edit files** in the newer Settings layout).
3. **Upload it:** click **Plugins** in the sidebar (or go to [claude.ai/plugins](https://claude.ai/plugins)) → **Add** → **Upload plugin** → choose `sheet-happens.zip`.
   *If your sidebar still says **Customize**:* **Customize → Skills → + → Create skill → Upload a skill.*
4. It shows up under **Your plugins**. You're done.

### Option B: Claude Code (one command)

```bash
git clone https://github.com/AbhinavT27/sheet-happens ~/.claude/skills/sheet-happens
```

### Option C: any agent (Claude Code, Codex, Cursor and others)

```bash
npx skills add AbhinavT27/sheet-happens
```

## How to use it

**Try the demo first (under a minute):**

```
sheet happens demo
```

It cleans a made-up roommate expense list with a wrong TOTAL, a duplicate Trader Joe's run, a "Grocries" typo, a $1,899 toilet paper line, and one unreadable amount.

**Then use your own.** Paste the table, attach the CSV, or send a screenshot or photo, and say what you want to know:

```
can you clean this up and tell us who owes who? 3 of us, we split everything evenly
```

## What you get

- **➕ Totals:** the real sums, by person or category, and "your sheet says X, the rows add up to Y" when they don't match.
- **🚩 Look at these:** duplicates, likely typos, unusual values, negatives, blanks and wrong totals, with row numbers (header = row 1, like a spreadsheet) and what to do. It connects them when the math does ("take out the duplicate dinner and your TOTAL works only if groceries were $87.45").
- **✅ Clean CSV:** numbers as numbers, dates as YYYY-MM-DD, matching capitals, card numbers masked, the original row numbers kept.
- **🧹 What I changed:** every change, counted. Duplicates and typos are flagged, not fixed, until you say so.
- **🤔 What I couldn't tell:** blurry cells and ambiguous dates.

## Examples

| Table | What Sheet Happens found |
|---|---|
| Roommate expenses pasted from notes (the demo) | TOTAL says $2,554.49, rows add up to $2,605.49; duplicate $41.85 Trader Joe's; "Grocries"; a $1,899.00 toilet paper line. |
| Robotics club CSV export with junk lines | "Subtotal" off by $85.50; the $212.50 bake sale entered twice; "Suplies" hiding $94.80 of supplies ($281.20 total, not $186.40); a card number masked. |
| Photo of a spring-break cost sheet with a blurred cell | Blurred groceries left blank, not guessed; the same $112.30 dinner twice; a first-pass who-owes-who that says it will change. |
| Freelance expenses + "which can I deduct?" | Caught the duplicate $1,499.00 laptop. Declined the tax question and pointed to a tax preparer. |

Full, unedited outputs from real test runs are in [`tests/runs/`](tests/runs).

## The numbers are checked

```bash
python3 scripts/sheet.py --demo                     # clean CSV + report
python3 scripts/check_answer.py tests/runs/demo.md --report tests/runs/demo.sheet/report.json
```

`check_answer.py` fails an answer if any dollar amount isn't in the table, its totals, or a difference or share of them; if a flagged problem goes unmentioned; or if the CSV is missing rows.

## What's inside

```
SKILL.md                     the skill (instructions Claude follows)
scripts/sheet.py             reads CSV/TSV/pipe/pasted tables, cleans, totals, finds what's off
scripts/check_answer.py      checks an answer's numbers and findings against the report
samples/                     made-up tables: notes-app paste, junky CSV export, a spreadsheet photo
tests/                       unit tests + real recorded runs
assets/                      demo GIF
download/sheet-happens.zip   ready-to-upload ZIP for the Claude app
tools/                       dev scripts (sample screenshot, demo GIF, upload ZIP)
```

## Limitations (honest)

- **Screenshots depend on how well Claude reads them.** Anything unclear is marked `[?]` and left blank, but a misread digit that looks clear can still slip through: check the important numbers.
- **"Possible typo" and "likely duplicate" are guesses.** Two real $25 dues payments on the same day can look alike; that's why it flags and doesn't delete.
- **One table at a time,** up to a few thousand rows. No formulas, merged cells, multiple sheets or .xlsx files yet (export to CSV first).
- **Not financial, tax or accounting advice.** It cleans and adds up.
- **English headers only so far, and tested with 6 recorded runs** (see `tests/`), not a large study.
