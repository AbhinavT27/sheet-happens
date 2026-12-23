import json, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import sheet  # noqa: E402
import check_answer as ca  # noqa: E402

S = ROOT / "samples"


def kinds(res):
    return [x["kind"] for x in res["look_at"]]


class Reading(unittest.TestCase):
    def test_demo_spaces_table(self):
        r = sheet.clean((S / "apartment-expenses.txt").read_text(), year=2026)
        self.assertEqual(r["format"], "spaces")
        self.assertEqual(r["headers"], ["Date", "Item", "Paid by", "Category", "Amount"])
        self.assertEqual(r["row_count"], 13)
        self.assertEqual(r["types"]["Amount"], "money")
        self.assertEqual(r["rows"][0]["Date"], "2026-03-01")

    def test_csv_with_junk_title_lines_and_repeated_header(self):
        r = sheet.clean((S / "club-treasury.csv").read_text())
        self.assertEqual(r["row_count"], 13)
        self.assertEqual(len(r["title_lines"]), 3)
        self.assertTrue(any("repeated header" in c["what"] for c in r["changes"]))

    def test_pipe_markdown_and_tsv(self):
        md = "| item | price |\n|---|---|\n| a | $1.00 |\n| b | $2.50 |\n"
        self.assertEqual(sheet.clean(md)["totals"], {"price": 3.5})
        tsv = "name\tamount\nx\t10\ny\t5\n"
        self.assertEqual(sheet.clean(tsv)["totals"], {"amount": 15.0})

    def test_csv_with_spaces_and_quoted_thousands(self):
        t = 'date, thing, cost\n2/3/2026, laptop, "$1,499.00"\n2/4/2026, mouse, $20.00\n'
        r = sheet.clean(t)
        self.assertEqual(r["totals"]["cost"], 1519.0)

    def test_unreadable_input(self):
        with self.assertRaises(sheet.SheetError):
            sheet.clean("rent food fun stuff savings")
        with self.assertRaises(sheet.SheetError):
            sheet.clean("   \n  ")


class Parsing(unittest.TestCase):
    def test_money_formats(self):
        self.assertEqual(sheet.parse_money("$1,204.50"), 1204.5)
        self.assertEqual(sheet.parse_money("(45.00)"), -45.0)
        self.assertEqual(sheet.parse_money("-$3"), -3.0)
        self.assertEqual(sheet.parse_money("1.234,50"), 1234.5)
        self.assertIsNone(sheet.parse_money("abc"))

    def test_dates(self):
        self.assertEqual(sheet.parse_date("Sep 12 2026").isoformat(), "2026-09-12")
        self.assertEqual(sheet.parse_date("3/14", year=2026).isoformat(), "2026-03-14")
        self.assertEqual(sheet.parse_date("2026-09-20").isoformat(), "2026-09-20")

    def test_day_first_detected(self):
        t = "date,amt\n13/02/2026,5\n01/03/2026,6\n"
        r = sheet.clean(t)
        self.assertEqual([x["date"] for x in r["rows"]], ["2026-02-13", "2026-03-01"])

    def test_unreadable_cells_stay_blank(self):
        r = sheet.clean((S / "apartment-expenses.txt").read_text(), year=2026)
        row14 = [x for x in r["rows"] if x["_row"] == 14][0]
        self.assertIsNone(row14["Amount"])
        self.assertTrue(any("unreadable" in u for u in r["unsure"]))

    def test_card_numbers_masked(self):
        r = sheet.clean((S / "club-treasury.csv").read_text())
        memo = [x["Memo"] for x in r["rows"] if x["_row"] == 5][0]
        self.assertEqual(memo, "paid with card •••• 1234")
        self.assertNotIn("4111", sheet.to_csv(r))


class Findings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo = sheet.clean((S / "apartment-expenses.txt").read_text(), year=2026)
        cls.club = sheet.clean((S / "club-treasury.csv").read_text(), group="Type")

    def test_wrong_total_caught(self):
        s = self.demo["stated_totals"][0]
        self.assertEqual((s["stated"], s["computed"], s["matches"]), (2554.49, 2605.49, False))
        self.assertEqual(kinds(self.demo)[0], "total doesn't add up")
        self.assertEqual(kinds(self.club)[0], "total doesn't add up")  # a lone "Subtotal" at the end counts

    def test_duplicates(self):
        self.assertIn({"kind": "likely duplicate", "rows": [6, 7], "detail": "same Amount (41.85), same date, similar description"}, self.demo["look_at"])
        self.assertIn([9, 10], [x["rows"] for x in self.club["look_at"] if x["kind"] == "exact duplicate"])

    def test_different_people_paying_dues_are_not_duplicates(self):
        dup_rows = [x["rows"] for x in self.club["look_at"] if "duplicate" in x["kind"]]
        self.assertNotIn([2, 3], dup_rows)

    def test_typos(self):
        details = [x["detail"] for x in self.demo["look_at"] + self.club["look_at"] if x["kind"] == "possible typo"]
        self.assertTrue(any("Grocries" in d for d in details))
        self.assertTrue(any("Suplies" in d for d in details))

    def test_case_only_variants_fixed(self):
        cats = {x["Category"] for x in self.demo["rows"]}
        self.assertNotIn("utilities", cats)

    def test_outlier_and_no_false_alarm(self):
        self.assertIn("unusual value", kinds(self.demo))
        trip = "Date  What  Who  Cost\nMar 14  Airbnb  Jess  $642.00\nMar 14  Gas  Omar  58.20\nMar 15  Food  Kai  $87.45\nMar 15  Surf  Jess  $240\nMar 16  Dinner  Omar  $112.30\nMar 17  Gas  Kai  $61.75\n"
        self.assertNotIn("unusual value", kinds(sheet.clean(trip, year=2026)))

    def test_grouped_totals(self):
        self.assertEqual(self.club["grouped"]["by"], "Type")
        self.assertEqual(self.club["grouped"]["totals"]["Fundraising"], 725.0)
        self.assertEqual(self.demo["grouped"]["totals"]["Priya"], 1971.36)

    def test_cli(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "sheet.py"), "--demo", "--out", "/tmp/_sheet_test"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("MISMATCH", r.stdout)
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "sheet.py"), str(S / "nope.txt")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)


class Checker(unittest.TestCase):
    def rep(self, run):
        return json.loads((ROOT / "tests" / "runs" / f"{run}.sheet" / "report.json").read_text())

    def test_recorded_runs_pass(self):
        for run in ["demo", "club", "screenshot", "nototal", "advice"]:
            res = ca.run_checks((ROOT / "tests" / "runs" / f"{run}.md").read_text(), self.rep(run))
            self.assertEqual([x for x in res if not x[1]], [], run)

    def test_runs_match_the_current_engine(self):
        for run in ["club", "screenshot", "nototal", "advice"]:
            d = ROOT / "tests" / "runs" / f"{run}.sheet"
            now = sheet.clean((d / "input.txt").read_text())
            old = self.rep(run)
            self.assertEqual(now["totals"], old["totals"], run)
            self.assertEqual(kinds(now), kinds(old), run)

    def test_made_up_number_fails(self):
        md = (ROOT / "tests" / "runs" / "demo.md").read_text().replace("$2,605.49", "$2,700.00", 1)
        r = {n: ok for n, ok, _ in ca.run_checks(md, self.rep("demo"))}
        self.assertFalse(r["every amount comes from the table or its totals"])

    def test_skipping_a_finding_fails(self):
        md = (ROOT / "tests" / "runs" / "demo.md").read_text()
        md = md.replace("row 12", "row X").replace("(row 12)", "(row X)")
        r = {n: ok for n, ok, _ in ca.run_checks(md, self.rep("demo"))}
        self.assertFalse(r["every flagged problem's rows are mentioned"])

    def test_dropping_csv_rows_fails(self):
        md = (ROOT / "tests" / "runs" / "demo.md").read_text().replace("13,2026-03-27,Water bill,Maya,Utilities,31.25\n", "")
        r = {n: ok for n, ok, _ in ca.run_checks(md, self.rep("demo"))}
        self.assertFalse(r["CSV block has every row (or says where the full file is)"])

    def test_bad_input_run_asks_for_the_table(self):
        t = (ROOT / "tests" / "runs" / "bad.md").read_text()
        self.assertIn("won't make up", t)
        self.assertNotIn("➕", t)


if __name__ == "__main__":
    unittest.main()
