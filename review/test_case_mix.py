"""Run python3 -m unittest discover -s review from the repository root."""
from argparse import ArgumentTypeError
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import case_mix as mix


class MixArithmetic(unittest.TestCase):
    def setUp(self):
        self.base = (Fraction(81, 144), Fraction(96, 96))
        self.steps = (Fraction(135, 144), Fraction(95, 96))

    def test_observed_mix(self):
        for pair, total in [(self.base, 177), (self.steps, 230)]:
            self.assertEqual(mix.score(pair, Fraction(3, 5)), Fraction(total, 240))

    def test_conflict_rate_extremes(self):
        for pair in (self.steps, self.base):
            self.assertEqual(mix.score(pair, 1), pair[0])
            self.assertEqual(mix.score(pair, 0), pair[1])
        for invalid in (-1, Fraction(101, 100)):
            with self.assertRaises(ValueError):
                mix.score(self.base, invalid)

    def test_exact_crossover(self):
        at = mix.equal_share(self.base, self.steps)
        self.assertEqual(at, Fraction(1, 37))
        self.assertEqual(mix.score(self.steps, at), mix.score(self.base, at))
        delta = Fraction(1, 10**12)
        self.assertLess(mix.score(self.steps, at - delta), mix.score(self.base, at - delta))
        self.assertGreater(mix.score(self.steps, at + delta), mix.score(self.base, at + delta))

    def test_control_sensitivity(self):
        self.assertEqual(mix.equal_share(self.base, (self.steps[0], Fraction(1))), 0)
        self.assertEqual(mix.equal_share((Fraction(18, 36), Fraction(1)),
                                         (Fraction(35, 36), Fraction(23, 24))), Fraction(3, 37))

    def test_no_unique_crossover(self):
        self.assertIsNone(mix.equal_share(self.base, self.base))
        self.assertIsNone(mix.equal_share(self.base, (Fraction(1, 2), Fraction(1, 2))))

    def test_parsing_and_rounding(self):
        for value in ("1/20", "0.05", ".05"):
            self.assertEqual(mix.parse_share(value), Fraction(1, 20))
        for invalid in ("", "-0.4", "5", "1/0", "5%", "1e200000", "0.1/2", "0" * 40):
            with self.assertRaises(ArgumentTypeError):
                mix.parse_share(invalid)
        self.assertEqual(mix.percent(Fraction(793, 800)), "99.13%")
        self.assertEqual(mix.percent(Fraction(1, 1)), "100.00%")

    def test_unrecognized_input(self):
        with TemporaryDirectory() as d:
            f = Path(d) / "rebuild.zip"
            f.write_bytes(b"Different document")
            with self.assertRaises(ValueError):
                mix.counts(f)


if __name__ == "__main__":
    unittest.main()
