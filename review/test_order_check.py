"""Run python3 -m unittest discover -s review from the repository root."""
from collections import Counter
from itertools import combinations
from math import factorial
import unittest

import order_check as check


class FileOrderTests(unittest.TestCase):
    def test_public_totals(self):
        rows = list(check.study())
        self.assertEqual(len(rows), 60)
        self.assertEqual(sum(sum(p.values()) for _, _, _, p in rows), 230)
        types = Counter((len(h), len(p)) for _, _, h, p in rows)
        self.assertEqual(types, {(2, 1): 37, (3, 1): 12, (3, 2): 4, (3, 3): 6, (4, 6): 1})

    def test_possible_pairs_without_permuting(self):
        # An admissible pair has no excluded document scoring above its weaker member.
        for case, _, hits, pairs in check.study():
            possible = set()
            for a, b in combinations(sorted(hits), 2):
                weakest = min(len(hits[a]), len(hits[b]))
                if all(len(hits[t]) <= weakest for t in hits if t not in (a, b)):
                    possible.add((a, b))
            self.assertEqual(set(pairs), possible, case)
            self.assertEqual(set(pairs.values()), {factorial(len(hits)) // len(possible)}, case)

    def test_policy(self):
        _, _, hits, pairs = next(row for row in check.study() if row[0] == "P9245")
        self.assertEqual(hits["Parking policy U76"], ["parking"])
        self.assertEqual(sum(n for pair, n in pairs.items() if "Parking policy U76" not in pair), 2)

    def test_amendment(self):
        _, _, hits, pairs = next(row for row in check.study() if row[0] == "P3529")
        self.assertEqual(hits["Signed amendment H82"], ["notice"])
        self.assertEqual(pairs, {("Account note H82", "Contract H82"): 6})

    def test_arrival_order_breaks_ties(self):
        scores = {"A": 3, "B": 1, "C": 1}
        self.assertEqual(check.select("BAC", scores), ("A", "B"))
        self.assertEqual(check.select("CAB", scores), ("A", "C"))
        self.assertEqual(check.select("ACB", scores), ("A", "C"))

    def test_token_rule(self):
        self.assertEqual(check.words("Fee, FEE: $4.50 to M32"), {"fee", "4", "50", "to", "m32"})

    def test_no_duplicate_identifiers(self):
        with self.assertRaises(ValueError):
            check.examine("header\n\nX\nA\n\nX\nB\n\nQuestion?")

    def test_version_guard(self):
        with self.assertRaises(ValueError):
            check.load("packs.jsonl", "0" * 64)


if __name__ == "__main__":
    unittest.main()
