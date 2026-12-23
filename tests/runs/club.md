### 🧾 Sheet Happens: Robotics Club Treasury Export
13 rows, 6 columns. 3 things to look at.
The "Subtotal" at the bottom is wrong. Your sheet says $212.25, but the rows add up to $297.75. Fix that before Friday.

**Supplies: you spent $281.20** ($186.40 on Arduino kits plus $94.80 on motors + wheels). The sheet only shows $186.40 under "Supplies" because the second purchase is typed as "Suplies" (see #3).

#### ➕ Totals
| | Amount |
|---|---|
| **Net total (money in minus money out)** | **$297.75** |
| Your sheet's "Subtotal" | $212.25 (off by $85.50) |

By Type (positive = money in, negative = money out):

| Type | Amount |
|---|---|
| Fundraising | $725.00 |
| Dues | $125.00 |
| Food | -$121.05 |
| Fees | -$150.00 |
| Supplies | -$186.40 |
| Suplies (typo) | -$94.80 |
| **Supplies, both spellings** | **-$281.20** |

#### 🚩 Look at these
1. **The subtotal doesn't add up (row 16).** It says $212.25; the 13 rows add up to $297.75, a gap of $85.50. The gap doesn't match the duplicate below or any single row, so I can't tell how that number was made. Don't present it; replace it with a SUM over the Amount column once you've settled #2.
2. **Bake sale is in there twice (rows 9 and 10).** Same date, same $212.50, same member, same "cash count" memo. If there was only one bake sale count, delete one row: fundraising drops to $512.50 and the net total becomes $85.25. If Chloe really turned in two separate $212.50 counts that day, keep both, but it's worth a note in the memo so nobody asks Friday.
3. **"Suplies" vs "Supplies" (rows 5 and 13).** Possible typo: row 13 (motors + wheels, $94.80) is spelled "Suplies", so any filter or pivot on "Supplies" misses it. Rename it to "Supplies" and the category total is $281.20.

Row numbers count the header as row 1 (the three title lines above it aren't counted), so add 3 if you're scrolling the original sheet.

#### ✅ Clean CSV
```csv
row,Date,Description,Member,Type,Amount,Memo
2,2026-09-04,Fall dues,Ava,Dues,25.00,
3,2026-09-04,Fall dues,Ben,Dues,25.00,
4,2026-09-05,Fall dues,Chloe,Dues,25.00,
5,2026-09-12,Arduino kits (x6),Ben,Supplies,-186.40,paid with card •••• 1234
6,2026-09-20,Pizza for build night,Ava,Food,-62.15,
7,2026-09-22,Fall dues,Dev,Dues,25.00,
9,2026-10-03,Bake sale,Chloe,Fundraising,212.50,cash count
10,2026-10-03,Bake sale,Chloe,Fundraising,212.50,cash count
11,2026-10-10,Competition entry fee,Dev,Fees,-150.00,
12,2026-10-18,Fall dues,Ellie,Dues,25.00,
13,2026-10-25,Motors + wheels,Ben,Suplies,-94.80,
14,2026-11-02,Sponsorship - local hardware store,Ava,Fundraising,300.00,
15,2026-11-15,Pizza for build night,Ava,Food,-58.90,
```

#### 🧹 What I changed
- Set aside the 3 title lines above the header (club name, "Generated 2026-11-30…", and an empty row).
- Removed 1 repeated header row (row 8, pasted in the middle of the data).
- Wrote all 12 non-ISO dates as YYYY-MM-DD (including "Sep 12 2026").
- Turned 13 amounts into plain numbers: "$25.00" → 25.00, "(186.40)" → -186.40, "25" → 25.00.
- Masked the card number in row 5's memo, keeping only the last 4. Worth doing in the shared sheet too before you put it on a screen.
- Matched capitals in 1 Type cell (row 4: "dues" → "Dues").
- Set aside the "Subtotal" row (row 16) and checked it against the real sum.

I didn't remove or rename anything; tell me which to fix (the duplicate, the typo, or both) and I'll redo the totals.
