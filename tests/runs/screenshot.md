### 🧾 Sheet Happens: Spring Break 2026 - who paid what
7 rows, 4 columns. 3 things to look at. Dinner on Mar 16 is in there twice (rows 6 and 7), and the groceries amount is blurred out, so the split below is a first pass, not the final word.

#### ➕ Totals

| | Cost |
|---|---|
| All rows (groceries blank) | $1,226.55 |
| Your sheet's TOTAL | $1,201.70 |

Your sheet says $1,201.70. The rows add up to $1,226.55, and that's *before* the groceries, which I couldn't read.

**By who paid**

| Who paid | Paid |
|---|---|
| Jess | $882.00 |
| Omar | $282.80 |
| Kai | $61.75 (plus the groceries) |

**Who owes who, as the sheet stands right now** (both dinners counted, groceries left out):

- Total $1,226.55 ÷ 3 = **$408.85** each
- Jess: paid $882.00 − $408.85 = **is owed $473.15**
- Omar: paid $282.80 − $408.85 = owes $126.05
- Kai: paid $61.75 − $408.85 = owes $347.10

So: **Kai pays Jess $347.10, Omar pays Jess $126.05.**

This will change. Kai paid for the groceries, so once that number is in, Kai owes less and Omar a bit more. If the second dinner goes, Omar's and Jess's numbers shift too.

#### 🚩 Look at these
1. **Dinner is in here twice (rows 6 and 7).** Same date, same $112.30, same payer; only the capital "O" differs. If it's one dinner, the second is $112.30 counted extra. If there really were two dinners, ignore this.
2. **Groceries amount is unreadable (row 4).** The cost is blurred in the photo, so I left it blank instead of guessing. Kai paid, so it matters for the split. Check the receipt and send me the number.
3. **The TOTAL doesn't add up (row 9).** Your sheet says $1,201.70; the rows I can read add up to $1,226.55. Those two connect: take out the duplicate dinner and the rows come to $1,114.25, which is $87.45 under your TOTAL. So *if* row 7 is a double entry *and* your TOTAL was right, the groceries would have been $87.45. That's arithmetic, not me reading the blur, so please confirm it against the receipt.

#### ✅ Clean CSV
```csv
row,Date,What,Who paid,Cost
2,2026-03-14,Airbnb (3 nights),Jess,642.00
3,2026-03-14,Gas,Omar,58.20
4,2026-03-15,Groceries,Kai,
5,2026-03-15,Surf lesson x4,Jess,240.00
6,2026-03-16,Dinner,Omar,112.30
7,2026-03-16,Dinner,Omar,112.30
8,2026-03-17,Gas,Kai,61.75
```

#### 🧹 What I changed
- Set aside the title line ("Spring Break 2026 - who paid what") above the header.
- Wrote all 7 dates as YYYY-MM-DD (year 2026, from your title).
- Turned 5 costs into plain numbers (dropped the `$`, so `$240` is now `240.00`).
- Made the capitals match in "Who paid": "omar" became "Omar" (1 row).
- Set aside the TOTAL row and checked it against the real sum.
- Left the groceries cost blank because it's unreadable.

I didn't remove or rename anything; tell me which to fix and I'll redo the totals. The fastest way to a final answer: **send me the groceries amount and tell me whether there were one or two dinners on Mar 16**, and I'll rerun the split.

#### 🤔 What I couldn't tell
- Row 4 (Groceries, Kai): the cost is blurred in the photo. Left blank, not guessed.
- Everything else read clearly.
