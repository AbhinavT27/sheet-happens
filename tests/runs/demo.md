Here's the demo: a made-up roommate expense list (`samples/apartment-expenses.txt`), run through the cleaner exactly as if you'd pasted it.

### 🧾 Sheet Happens: Apartment 4B shared expenses, March
13 rows, 5 columns. 6 things to look at. The TOTAL line is wrong: your sheet says $2,554.49, but the rows add up to $2,605.49.

#### ➕ Totals

| | Amount |
|---|---:|
| **Rows add up to** | **$2,605.49** |
| Your sheet's TOTAL (row 15) | $2,554.49 |
| Difference | $51.00 short |

**By who paid**

| Paid by | Amount |
|---|---:|
| Priya | $1,971.36 |
| Maya | $402.13 |
| Theo | $232.00 |

Both totals leave out row 14, whose amount is unreadable, so the real number is that much higher once you fill it in.

#### 🚩 Look at these
1. **The TOTAL doesn't add up (row 15).** It says $2,554.49; the rows add up to $2,605.49, so it's $51.00 short. That gap doesn't match the duplicate below ($41.85) or any single row, so it isn't just one line left out. Re-add it from the rows rather than trusting it.
2. **Likely duplicate charge (rows 6 and 7).** Row 7 is row 6 again: same day (Mar 9), same Trader Joe's, same $41.85, same payer. Row 6 even has its own typo. If it's one trip, drop one and Theo's total falls by $41.85.
3. **Unusual value (row 12).** Toilet paper for $1,899.00. That one line is most of Priya's $1,971.36 and most of the whole sheet. Possibly a slipped decimal; check the receipt. I won't guess the right number.
4. **Missing amount (row 14).** Priya's Mar 30 Costco run reads `$[?]`. Left blank, so it's not in any total.
5. **Possible typo (row 6, Category).** "Grocries" should probably be "Groceries". Matters if you total by category.
6. **Possible typo (row 11, Item).** "Trader Joes" vs "Trader Joe's" everywhere else. Cosmetic, but it splits the store in two if you group by item.

#### ✅ Clean CSV
```csv
row,Date,Item,Paid by,Category,Amount
2,2026-03-01,Rent share top-up,Maya,Housing,150.00
3,2026-03-02,Trader Joe's,Theo,Groceries,64.20
4,2026-03-04,Internet bill,Priya,Utilities,59.99
5,2026-03-06,Costco run,Maya,Groceries,132.48
6,2026-03-09,Trader Joe's,Theo,Grocries,41.85
7,2026-03-09,Trader Joe's,Theo,Groceries,41.85
8,2026-03-12,Dish soap + sponges,Priya,Household,12.37
9,2026-03-15,Electric bill,Maya,Utilities,88.40
10,2026-03-18,Pizza night,Theo,Food,46.00
11,2026-03-21,Trader Joes,Theo,Groceries,38.10
12,2026-03-24,Toilet paper,Priya,Household,1899.00
13,2026-03-27,Water bill,Maya,Utilities,31.25
14,2026-03-30,Costco run,Priya,Groceries,
```
The `row` column is the original row number (header = row 1), so you can find each line in the source. Full file: `.sheet/clean.csv`.

#### 🧹 What I changed
- Set aside 1 title line above the header ("APARTMENT 4B SHARED EXPENSES - MARCH...").
- Wrote 13 dates as YYYY-MM-DD (3/1 became 2026-03-01).
- Turned 12 money cells like `$1,899.00` into plain numbers.
- Matched capitals in 1 category: row 9 "utilities" became "Utilities".
- Set aside the TOTAL row (row 15) and checked it against the real sum. It didn't match.
- Left row 14's unreadable amount blank.

I didn't remove or rename anything: the duplicate, the typos and the $1,899.00 are all still in there. Tell me which to fix and I'll redo the totals.

#### 🤔 What I couldn't tell
- **Row 14, Amount:** written as `$[?]` in the source, so it's blank here and missing from every total.
- **Year:** the dates had none. I used 2026; if this was a different March, say so and I'll rerun with that year.

---
Want to try a screenshot instead? There's one in `samples/trip-costs-screenshot.png`. Or paste your own table, or say "remove the duplicate" or "split it between the three of us".
