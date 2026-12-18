"""Arithmetic and behavior checks. Run python3 -m unittest discover -s changes."""
import csv
from fractions import Fraction
import importlib.util
from itertools import permutations
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parent
module = importlib.util.spec_from_file_location("change_check", ROOT / "check.py")
check = importlib.util.module_from_spec(module)
module.loader.exec_module(check)


def numbers(s):
    plain = re.sub(r"(?<=[0-9]),(?=[0-9]{3}\b)", "", s)
    return [Fraction(x) for x in re.findall(r"[0-9]+(?:\.[0-9]+)?", plain)]


def recalculate(code, docs):
    """Derive both comparable numbers again from the words the reader sees."""
    body = [d.split("\n", 1)[1] for d in docs]
    values = [numbers(text) for text in body]
    a, b, c = values[:3]
    if code == "P3406":
        return c[-1] * a[0], b[-1] * a[0]
    if code == "P6512":
        return (sum(c) - a[0]) // 60 * a[1], b[0] * a[1]
    if code == "P5106":
        contacts = a[0] + a[3] - a[1] - a[4]
        return 100 * (a[2] + a[5]) / contacts, c[0]
    if code == "P1464":
        return (c[0] - c[1]) * a[0], b[0] * 3
    if code == "P2097":
        if not body[3].startswith("Four sensors in hall, two in lobby."):
            raise ValueError("Expected six fitted sensors")
        return a[0] + (4 + 2) * a[1] - c[0], b[0]
    if code == "P6447":
        return (c[0] - c[1]) * 1000 * b[0], a[0] * a[1] * b[0]
    if code == "P5826":
        return (b[-1] - b[-2]) * a[0], c[-1] * a[0]
    if code == "P9407":
        return (sum(a) - b[0]) * b[1], c[0] * b[1]
    if code == "P8911":
        return a[0] * b[0], c[0]
    if code == "P4683":
        def allowance(text):
            names = "zero one two three four five six seven".split()
            full = names.index(text.lower().split()[0])
            part = names.index(text.lower().split(" and ")[1].split()[0])
            if full + part != 8:
                raise ValueError("Staff count changed")
            return full * b[0] + part * (b[0] / 2 + b[1])
        return allowance(body[0]), allowance(body[2])
    if code == "P8799":
        return a[0] * c[0] + sum(a[1:]), b[0]
    if code == "P2556":
        def pay(total_minutes):
            base, rate, multiplier = c
            return base * rate + (total_minutes - base * 60) * rate * multiplier / 60
        return pay(sum(a[:5]) * 60 + sum(a[5:])), pay((b[0] + b[1]) * 60 + b[2])
    if code == "P1211":
        return min(b[0], c[0]), min(a[0], c[0])
    if code == "P8460":
        def invoice(count):
            cost, trigger, percent = a
            return count * cost * ((100 - percent) / 100 if count > trigger else 1)
        return invoice(b[0] * b[1] + sum(b[2:])), invoice(c[0])
    if code == "P4362":
        return a[0], c[0]
    if code == "P4793":
        return b[0] * b[1] + b[2] * b[3], a[0] * c[0]
    if code == "P9223":
        return b[0] * c[0], a[0] * c[0]
    if code == "P6561":
        base = a[0] * (100 + a[1]) / 100
        discount = base * c[-1] / 100 if "%" in body[2] else c[-1]
        return base - discount, b[-1]
    raise ValueError("Unknown source case")


def extract(case, order, n):
    """Pick successive best matches, without calling the main ranking functions."""
    def words(text):
        return set(re.sub("[^0-9a-z]", " ", text.lower()).split())
    terms = words(case["question"])
    docs = [case["records"][i] for i in order]
    selected = []
    while docs and len(selected) < n:
        scores = [sum(word in terms for word in words(text)) for text in docs]
        selected.append(docs.pop(scores.index(max(scores))))
    return selected


class RecordChecks(unittest.TestCase):
    def test_arithmetic_from_visible_text(self):
        for card in check.tasks():
            with self.subTest(source=card["source"], version=card["version"]):
                docs = card["prompt"].split("\n\n")[2:-1]
                self.assertEqual(tuple(docs), card["records"])
                a, b = recalculate(card["source"], docs)
                self.assertEqual((a, b), (card["left"], card["right"]))
                self.assertEqual(card["expected"], "HOLD" if a != b else f"READY {a}")

    def test_coverage_and_isolation(self):
        base = {r["id"]: r["prompt"] for r in
                map(json.loads, (ROOT.parent / "packs.jsonl").read_text(encoding="utf-8").splitlines())}
        groups = list(check.sets())
        self.assertEqual(len(groups), 18)
        for spec, cards in groups:
            before = cards[0]
            self.assertEqual(before["prompt"].split("\n\n", 1)[1], base[spec["id"]])
            self.assertEqual([c["expected"] == "HOLD" for c in cards], [True, False, False, True])
            self.assertNotEqual(cards[1]["expected"], cards[2]["expected"])
            for card in cards[1:]:
                original = before["prompt"].split("\n\n")
                changed = card["prompt"].split("\n\n")
                self.assertEqual(len(original), len(changed))
                diffs = [i for i, pair in enumerate(zip(original, changed)) if pair[0] != pair[1]]
                self.assertEqual(len(diffs), 1)
                self.assertTrue(2 <= diffs[0] < len(original) - 1)
                self.assertEqual(original[diffs[0]].splitlines()[0], changed[diffs[0]].splitlines()[0])

    def test_every_order(self):
        groups = {s["id"]: group for s, group in check.sets()}
        n = 0
        for limit in (1, 2, 3, 4):
            for row in check.comparison_rows(limit):
                cards = groups[row["case"]]
                before, after = cards[0], cards[check.VARIANTS.index(row["variant"])]
                flags = []
                for order in permutations(range(len(before["records"]))):
                    src = extract(before, order, limit)
                    dest = extract(after, order, limit)
                    self.assertEqual(tuple(src), check.view(before, order, limit))
                    self.assertEqual(tuple(dest), check.view(after, order, limit))
                    flags.append(src == dest)
                    n += 1
                self.assertEqual((len(flags), sum(flags), flags[0]),
                                 (row["orders"], row["identical_orders"], row["identical_published_order"]))
        self.assertEqual(n, 1512)

    def test_summary_and_csv(self):
        self.assertEqual([check.summary(n)["same_excerpt_in_published_order"]
                          for n in (1, 2, 3, 4)], [23, 11, 0, 0])
        r = check.summary()
        self.assertEqual([r["same_excerpt_in_every_order"], r["same_excerpt_in_some_orders"],
                          r["same_excerpt_in_no_order"]], [4, 17, 15])
        self.assertEqual(r["orders_checked_for_resolutions"], 252)
        with (ROOT / "comparisons.csv").open(encoding="utf-8", newline="") as f:
            self.assertEqual(list(csv.DictReader(f)),
                             [{k: str(v) for k, v in row.items()} for row in check.comparison_rows()])

    def test_minutes(self):
        cards = next(g for s, g in check.sets() if s["id"] == "P6512")
        self.assertIn("89 minutes", cards[3]["prompt"])
        self.assertIn("90 minutes", cards[2]["prompt"])
        self.assertEqual(cards[3]["expected"], "HOLD")
        self.assertEqual(cards[2]["expected"], "READY 240")
        self.assertEqual(len({check.view(t, order, 2) for t in (cards[2], cards[3])
                              for order in permutations(range(3))}), 1)

    def test_scores(self):
        expected = {t["id"]: t["expected"] for t in check.tasks()}
        r = check.score(expected)
        self.assertEqual((r["exact"], r["whole_sets"]["all_four_correct"]), (72, 18))
        self.assertEqual(r["resolution_pairs"]["both_correct"], 36)
        first = next(check.sets())[1]
        del expected[first[0]["id"]]
        expected[first[1]["id"]] = "READY 77"
        expected[first[2]["id"]] = "UNSURE"
        expected[first[3]["id"]] = "READY 100"
        r = check.score(expected)
        self.assertEqual((r["missing"], r["wrong_number"], r["unsure"], r["ready_on_conflict"]), (1, 1, 1, 1))
        self.assertEqual((r["exact"], r["whole_sets"]["all_four_correct"]), (68, 17))
        self.assertEqual(check.score({})["missing"], 72)

    def test_fixed_hold(self):
        r = check.score({t["id"]: "HOLD" for t in check.tasks()})
        self.assertEqual((r["correct_holds"], r["hold_after_resolution"]), (36, 36))
        self.assertEqual(r["resolution_pairs"]["both_correct"], 0)
        self.assertEqual(r["unchanged_decision_pairs"]["both_correct"], 18)
        self.assertEqual(r["whole_sets"]["all_four_correct"], 0)

    def test_formats(self):
        for value in ["ready 7", "", "READY 1.0", "READY 3\nHOLD", "READY ٠", "HOLD.", "READY 03"]:
            self.assertEqual(check.label(value), "invalid")
        self.assertEqual(check.label(" READY 900\n"), "READY 900")
        with self.assertRaises(ValueError):
            check.score({"bogus": "HOLD"})

    def test_input_errors(self):
        uid = check.tasks()[0]["id"]
        row = json.dumps({"id": uid, "reply": "HOLD"})
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "in.jsonl"
            for bad in [row + "\n" + row, row[:-1] + ', "reply":"HOLD"}', "null", "{}",
                        row.replace(uid, "unknown"), row.replace('"HOLD"', '[]'), "[", row + "\n\n"]:
                f.write_text(bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    check.read_replies(f)

    def test_cli(self):
        call = [sys.executable, "-I", "-B", str(ROOT / "check.py")]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "tasks.jsonl"
            subprocess.run(call + ["prepare", str(path)], check=True, capture_output=True)
            lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(lines), 72)
            self.assertTrue(all(set(t) == {"id", "prompt"} for t in lines))
            safe = path.read_bytes()
            for args in [["prepare", str(path)], ["audit", "--csv", str(path)]]:
                self.assertNotEqual(subprocess.run(call + args, capture_output=True).returncode, 0)
                self.assertEqual(safe, path.read_bytes())
            f = Path(tmp) / "out.jsonl"
            f.write_text(json.dumps({"id": lines[0]["id"], "reply": "HOLD"}), encoding="utf-8")
            self.assertNotEqual(subprocess.run(call + ["score", str(f), "--complete"], capture_output=True).returncode, 0)
            responses = [json.dumps({"id": t["id"], "reply": t["expected"]}) for t in check.tasks()]
            f.write_text("\n".join(reversed(responses)), encoding="utf-8")
            result = subprocess.check_output(call + ["score", str(f), "--complete"])
            self.assertEqual(json.loads(result)["exact"], 72)


if __name__ == "__main__":
    unittest.main()
