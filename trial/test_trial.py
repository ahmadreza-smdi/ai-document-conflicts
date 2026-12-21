"""Run from the project root with python3 -m unittest discover -s trial."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

import coverage_check as check
import replay

HERE = check.HERE


class Coverage(unittest.TestCase):
    def setUp(self):
        self.plan = dict(systems=["one", "two"], conditions=["sentence", "steps"],
                         repeats=["1", "2"], cases=check.case_ids()[:2])
        self.rows = [dict(zip(check.KEY, key), reply="hidden text")
                     for key in itertools.product(*check.validate(self.plan))]

    def report(self, rows):
        return check.inspect(self.plan, enumerate(rows, 1))

    def test_all(self):
        result = self.report(self.rows[::-1])
        self.assertTrue(result["complete"])
        self.assertEqual(result["expected"], 16)
        self.assertEqual(len(result["groups"]), 8)
        self.assertNotIn("hidden text", json.dumps(result))

    def test_no_rows(self):
        result = self.report([])
        self.assertFalse(result["complete"])
        self.assertEqual(result["missing"], 16)

    def test_missing_whole_group(self):
        result = self.report(self.rows[2:])
        self.assertEqual(result["groups"][0]["missing"], self.plan["cases"])
        self.assertEqual(result["missing"], 2)

    def test_equal_total_wrong_case(self):
        result = self.report(self.rows[1:] + [self.rows[1]])
        self.assertEqual(result["rows"], 16)
        self.assertEqual(result["received"], 15)
        self.assertEqual(result["groups"][0]["missing"], self.plan["cases"][:1])
        self.assertEqual(result["errors"], [dict(line=16, issue="duplicate")])

    def test_extra_unknown(self):
        for key in check.KEY:
            with self.subTest(key=key):
                result = self.report(self.rows + [dict(self.rows[0], **{key: "hidden text"})])
                self.assertEqual(result["missing"], 0)
                self.assertFalse(result["complete"])
                self.assertNotIn("hidden text", json.dumps(result))
                self.assertEqual(result["errors"][0]["fields"], [key])

    def test_bad_replies(self):
        for value in ["", "\n\t", 5, [], None]:
            result = self.report([dict(self.rows[0], reply=value)] + self.rows[1:])
            self.assertEqual(result["missing"], 1)
            self.assertEqual(result["errors"][0]["issue"], "empty reply")

    def test_bad_labels(self):
        for bad in [None, {}, 12, dict(self.rows[0], repeat=1), dict(self.rows[0], system="one ")]:
            self.assertEqual(self.report([bad])["errors"][0]["issue"], "invalid labels")

    def test_bad_plan(self):
        for plan in [None, {}, dict(self.plan, typo="a"), dict(self.plan, systems=[]),
                     dict(self.plan, systems=["a", "a"]), dict(self.plan, cases=["P0000"]),
                     dict(self.plan, conditions=["other"]), dict(self.plan, repeats=[1]),
                     dict(self.plan, systems=["a\nb"]), dict(self.plan, systems=["\u200c"])]:
            with self.assertRaises(ValueError):
                check.validate(plan)

    def test_strict_json(self):
        for line in ['{"id":"X","id":"X"}', '{"reply":NaN}', '[']:
            with self.assertRaises(ValueError):
                check.strict_json(line)

    def test_utf8(self):
        self.assertTrue(check.token("نمونه‌های فارسی"))
        self.assertTrue(check.token("تجربة أولى"))

    def test_example(self):
        plan = json.loads((HERE / "hand-plan.json").read_text(encoding="utf-8"))
        result = check.inspect(plan, check.read_rows(HERE.parent / "example.jsonl"))
        self.assertEqual((result["received"], result["missing"]), (3, 3))
        self.assertEqual(result["groups"][1]["received"], 0)
        full = json.loads((HERE / "example-plan.json").read_text(encoding="utf-8"))
        self.assertEqual(check.inspect(full, [])["expected"], 180)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            p, r = (Path(tmp) / name for name in ("plan", "rows"))
            p.write_text(json.dumps(self.plan), encoding="utf-8")
            good = "\n".join(map(json.dumps, self.rows))
            for content, status in [(good, 0), (good + "\n" + good, 1), ("", 1),
                                    ('\n{"reply":"hidden text","reply":0}', 2)]:
                r.write_text(content, encoding="utf-8")
                proc = subprocess.run([sys.executable, str(HERE / "coverage_check.py"),
                                       str(p), str(r), "--json"], capture_output=True)
                self.assertEqual(proc.returncode, status)
                self.assertNotIn(b"hidden text", proc.stdout + proc.stderr)
                if status != 2:
                    self.assertEqual(json.loads(proc.stdout)["complete"], status == 0)
                else:
                    self.assertIn(b"line 2", proc.stderr)


class Replay(unittest.TestCase):
    def setUp(self):
        self.results = list(replay.scenarios(*replay.inputs()))

    def test_counts(self):
        before, *omissions = self.results
        self.assertEqual((before["silent"], before["conflicts"], before["replies"]), (13, 324, 540))
        self.assertEqual(len(omissions), 9)
        for item in omissions:
            self.assertEqual((item["full_groups"], item["replies"], item["planned_missing"],
                              item["conflicts"]), (8, 480, 60, 288))
            self.assertEqual(item["matched_highest"], "astra")
        self.assertEqual([x["available_highest"] for x in omissions if x["available_highest"]
                          != before["available_highest"]], ["luna", "sol"])
        self.assertEqual([x["omitted_condition"] for x in omissions if not x["silent"]], ["ordinary"])

    def test_first_omission(self):
        row = self.results[1]
        self.assertEqual(row["omitted_system"], "gpt-6-luna")
        self.assertEqual(row["silent"], 0)
        self.assertEqual([row["matched_" + model + "_warn"] for model in replay.MODELS.values()],
                         [62, 56, 64])

    def test_uncertainty(self):
        for row in self.results[1:]:
            need = row["missing_warn_needed_to_lead"]
            self.assertGreater(need, 0)
            self.assertEqual(row["max_possible_warn"] - row["known_warn"], 36)
            self.assertEqual(row["known_warn"] + need, row["best_complete_peer_warn"] + 1)
            self.assertEqual(row["planned_conflicts_for_system"], 108)
        self.assertEqual(self.results[1]["missing_warn_needed_to_lead"], 27)
        self.assertEqual(sum(r["missing_warn_needed_to_lead"] <= 36 for r in self.results[1:]), 6)

    def test_table(self):
        saved = (HERE / "omissions.csv").read_text(encoding="utf-8")
        self.assertEqual(saved, replay.to_csv(self.results))

    def test_wrong_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("replies.jsonl", b"0" * 458111)
            with self.assertRaises(ValueError):
                replay.original(path)


if __name__ == "__main__":
    unittest.main()
