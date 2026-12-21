"""Small independent checks of the offline case analysis."""
import csv
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import zipfile

import warnings_by_case as audit


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = audit.cases()
        cls.ids = {i for i, t in cls.key.items() if t == "conflict"}
        with (audit.HERE.parent / "trial/first-pass.csv").open(newline="", encoding="utf-8") as f:
            cls.rows = list(csv.DictReader(f))

    def test_summary(self):
        matrix = audit.index(self.rows, self.key)
        self.assertEqual(list(audit.summary(matrix, self.ids)),
                         [("ordinary", [6, 6, 15, 9], 63), ("sentence", [4, 5, 4, 23], 82),
                          ("steps", [0, 0, 8, 28], 100)])

    def test_lists(self):
        grouped = {mode: self.ids - {r["id"] for r in self.rows
                   if r["condition"] == mode and r["code"] == "WARN"} for mode in audit.MODES}
        self.assertEqual(grouped["ordinary"], {"P1735", "P2097", "P4555", "P6452", "P6512", "P8911"})
        self.assertEqual(grouped["sentence"], {"P4555", "P5433", "P6452", "P9968"})
        self.assertEqual(grouped["ordinary"] & grouped["sentence"], {"P4555", "P6452"})
        self.assertFalse(grouped["steps"])

    def test_dashboard(self):
        matrix = audit.index(self.rows, self.key)
        grades = [[matrix["P6452", p, m] for m in audit.MODELS] for p in audit.MODES]
        self.assertEqual(grades, [["SILENT", "MENTION", "MENTION"], ["MENTION"] * 3,
                                  ["WARN", "MENTION", "WARN"]])

    def test_reordered(self):
        first = audit.index(self.rows, self.key)
        second = audit.index(reversed(self.rows), self.key)
        self.assertEqual(audit.render(first, self.ids), audit.render(second, self.ids))

    def test_saved_table(self):
        output = io.StringIO()
        with redirect_stdout(output):
            audit.run()
        self.assertIn("100/108", output.getvalue())

    def test_missing(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            audit.index(self.rows[1:], self.key)

    def test_duplicate_masks_omission(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            audit.index(self.rows[1:] + [self.rows[-1]], self.key)

    def test_code_vs_truth(self):
        for code, invalid in [("OK", "WARN"), ("WARN", "OK")]:
            row = next(r for r in self.rows if r["code"] == code)
            with self.assertRaisesRegex(ValueError, "grade"):
                audit.index([dict(row, code=invalid)], self.key)

    def test_unknown_slot(self):
        for key in ["id", "condition", "system", "repeat"]:
            with self.assertRaisesRegex(ValueError, "slot"):
                audit.index([dict(self.rows[0], **{key: "x"})], self.key)

    def test_same_size_changed_grade(self):
        altered = [dict(r) for r in self.rows]
        r = next(r for r in altered if r["code"] == "WARN")
        r["code"] = "MENTION"
        with self.assertRaisesRegex(ValueError, "Grades differ"):
            audit.matrices(self.rows, self.key, altered)

    def test_wrong_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "short.zip"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("replies.jsonl", "{}")
            with self.assertRaisesRegex(ValueError, "Wrong replies"):
                audit.archive_rows(p)

    def test_altered_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "different.zip"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("replies.jsonl", b" " * 458111)
            with self.assertRaisesRegex(ValueError, "differ"):
                audit.archive_rows(p)


if __name__ == "__main__":
    unittest.main()
