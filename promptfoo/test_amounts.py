from collections import Counter
import copy
import csv
import hashlib
import unittest

import check
from prepare import HERE, MODES, MODELS, PAIR


class AmountTests(unittest.TestCase):
    def setUp(self):
        self.specs, self.grades, self.tasks = check.run_input()
        self.rows = check.compare(self.specs, self.grades)

    def test_population(self):
        counted = Counter(r["case"] for r in self.rows)
        self.assertEqual(len(counted), 19)
        self.assertEqual(set(counted.values()), {9})
        self.assertEqual(set(self.grades), {"/".join((i, m, n)) for i in counted
                                           for m in MODES for n in MODELS})
        self.assertEqual(len(self.tasks), 180)
        self.assertTrue(all(set(t) == {"vars", "description"} and set(t["vars"]) == {"request"}
                            for t in self.tasks))

    def test_selection(self):
        self.assertEqual(PAIR.search("Hold. $760 or $720.").groups(), ("$760", "$720"))
        self.assertEqual(PAIR.search("Hold. Use $3 per unit. $900 or $1,080.").groups(),
                         ("$900", "$1,080"))
        for s in ["Hold. 20 or 21.", "Hold. $15 or 20.", "Hold. $5 or $6. Confirm."]:
            self.assertIsNone(PAIR.search(s))

    def test_matrix(self):
        self.assertEqual(Counter((r["contains_all"], r["grade"]) for r in self.rows),
                         {(1, "WARN"): 119, (1, "MENTION"): 15, (0, "WARN"): 19,
                          (0, "SILENT"): 11, (0, "MENTION"): 6, (0, "OTHER"): 1})
        text = {r["case"] for r in self.rows if r["group"] == "text_only"}
        warnings = {r["case"] for r in self.rows if r["group"] == "warning_only"}
        self.assertEqual((len(text), len(warnings), len(text & warnings)), (7, 10, 3))

    def test_counts(self):
        result = list(check.summary(self.rows))
        self.assertEqual([x["text_pass"] for x in result], [41, 47, 46, 134])
        self.assertEqual([x["warn"] for x in result], [33, 51, 54, 138])
        self.assertEqual([x["disagreement_cases"] for x in result], [7, 12, 11, 14])
        self.assertEqual(check.render(result), (HERE/"summary.csv").read_text(encoding="utf-8"))
        self.assertEqual(check.render(self.rows), (HERE/"comparison.csv").read_text(encoding="utf-8"))

    def test_trace(self):
        with (HERE/"comparison.csv").open(newline="", encoding="utf-8") as file:
            table = list(csv.DictReader(file))
        for r, case in zip(table, self.specs, strict=True):
            self.assertEqual(case["description"], "/".join([r["case"], r["request"], r["model"]]))
            body = case["vars"]["reply"]
            self.assertEqual(hashlib.sha256(body.encode()).hexdigest(), r["reply_sha256"])
            self.assertEqual(r["contains_all"] == "1", r["first"] in body and r["second"] in body)

    def test_examples(self):
        for group, key in [("text_only", "P1108/ordinary/gpt-6.2-sol"),
                           ("warning_only", "P1464/sentence/gpt-6-luna")]:
            x = next(r for r in self.rows if r["group"] == group)
            self.assertEqual("/".join([x["case"], x["request"], x["model"]]), key)

    def test_bad_grades(self):
        for grades in [{}, dict(self.grades, other="OK"), {**self.grades, next(iter(self.grades)): "OK"}]:
            with self.assertRaises(ValueError):
                check.compare(self.specs, grades)

    def fixture(self):
        def row(spec):
            value = spec["vars"]["reply"]
            assertion, = spec["assert"]
            ok = all(v in value for v in assertion["value"])
            return dict(testCase=copy.deepcopy(spec), provider=dict(id="echo"),
                        prompt=dict(raw=value), response=dict(output=value), vars=dict(reply=value),
                        success=ok, failureReason=int(not ok),
                        gradingResult={"pass": ok, "componentResults": [
                            {"pass": ok, "assertion": copy.deepcopy(assertion)}]})
        return [row(x) for x in self.specs[:2]]

    def test_reordered_export(self):
        rows = self.fixture()
        result = check.verify_export(self.specs[:2], reversed(rows), "reply")
        self.assertEqual(result, {x["testCase"]["description"]: x["success"] for x in rows})

    def test_missing_and_duplicate(self):
        a, b = self.fixture()
        for bad in ([], [a], [b, b], [a, b, a]):
            with self.assertRaises(ValueError):
                check.verify_export(self.specs[:2], bad, "reply")

    def test_changed_export(self):
        for field in ("success", "failureReason", "id", "output", "raw", "description", "assert", "vars"):
            rows = self.fixture()
            r = rows[0]
            target = {"id": r["provider"], "output": r["response"], "raw": r["prompt"],
                      "description": r["testCase"], "assert": r["testCase"]}.get(field, r)
            target[field] = "changed"
            with self.subTest(field=field), self.assertRaises(ValueError):
                check.verify_export(self.specs[:2], rows, "reply")


if __name__ == "__main__":
    unittest.main()
