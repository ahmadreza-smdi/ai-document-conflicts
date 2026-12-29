"""Run with python3 -B -m unittest -v test_compare_runs."""
from contextlib import redirect_stdout, redirect_stderr
import io
from itertools import combinations, permutations
import json
from pathlib import Path
import tempfile
import unittest

from compare_runs import main, read_key, read_run, compare, view
from reproduce import ROOT, build, opposite
from tfidf import rank


class Files(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.header = 'query-id\tcorpus-id\tscore\n'
        self.key = self.put('labels', self.header + 'A\tX\t1\nA\tY\t1\nB\tX\t1\n')
        self.labels = read_key(self.key)
        self.records = 'A Q0 X 1 4 m\nA Q0 Y 2 4 m\nB Q0 Z 1 1 m\n'
        self.base = self.put('ref', self.records)
        self.new = self.put('new', 'A Q0 X 1 10 n\nB Q0 X 1 -1 n\n')

    def put(self, name, raw):
        dest = self.directory / name
        dest.write_text(raw, encoding='utf-8')
        return dest

    def test_strict_positive_labels(self):
        for text in ['', 'X Y Z', self.header, self.header + 'A\tX\t0',
                     self.header + 'A\tX\t1\nA\tX\t1', self.header + 'A\t\t1',
                     self.header + 'A\tX X\t1']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                read_key(self.put('bad', text))

    def test_invalid_runs(self):
        for s in ['', 'A Q0 X 1 4 m', self.records + 'C Q0 X 1 1 m',
                  self.records + 'A Q0 X 3 2 m', self.records + 'A Q0 Z 1 2 m',
                  self.records + 'B Q0 X 3 1 m', self.records + 'B Q0 X 2 2 m',
                  self.records + 'B Q0 X 2 1 extra', self.records + 'bad',
                  self.records.replace('Q0', '0')]:
            with self.subTest(s=s), self.assertRaises(ValueError):
                read_run(self.put('bad', s), self.labels)

    def test_invalid_numbers(self):
        for rank, score in [('0', '2'), ('-1', '1'), ('1.0', '2'), ('2', 'NaN'),
                            ('2', '-Inf'), ('2', '1.1.1'), ('2', 'Inf')]:
            with self.subTest(rank=rank, score=score), self.assertRaises(ValueError):
                read_run(self.put('bad', self.records + f'B Q0 X {rank} {score} m'), self.labels)

    def test_absence_requires_consent(self):
        one = self.put('partial', 'A Q0 X 1 4 m')
        result = read_run(one, self.labels, True)
        self.assertEqual(result['B'], [])
        with self.assertRaises(ValueError):
            read_run(self.put('empty', ''), self.labels, True)

    def test_tied_order_uses_rank_even_if_rows_reversed(self):
        mixed = self.put('mixed', '\n'.join(reversed(self.records.splitlines())))
        self.assertEqual([x for x, _ in read_run(mixed, self.labels)['A']], ['X', 'Y'])

    def test_score_precision(self):
        f = self.put('scores', self.records.replace('Y 2 4', 'Y 2 4.00000000000000001'))
        with self.assertRaises(ValueError):
            read_run(f, self.labels)

    def test_same_total_different_questions(self):
        a = read_run(self.base, self.labels)
        b = read_run(self.new, self.labels)
        r = compare(self.labels, a, b, 2)
        self.assertEqual(r['before']['complete'], r['after']['complete'])
        self.assertEqual(r['groups']['gain'], ['B'])
        self.assertEqual(r['groups']['loss'], ['A'])
        self.assertEqual(r['after']['mean_recall'], 0.75)
        self.assertEqual(r['rows'][0]['after']['missing'], ['Y'])

    def test_invalid_or_unpaired(self):
        a = read_run(self.base, self.labels)
        for k in (0, -3, True, 2.5):
            with self.assertRaises(ValueError):
                compare(self.labels, a, a, k)
        with self.assertRaises(ValueError):
            compare(self.labels, a, {'A': a['A']}, 2)

    def test_command_exit_codes(self):
        args = [str(x) for x in (self.key, self.base, self.new)]
        with redirect_stdout(io.StringIO()) as f:
            self.assertEqual(main(args + ['--json', '--fail-on-loss']), 1)
        self.assertEqual(json.loads(f.getvalue())['groups']['loss'], ['A'])
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(args), 0)
            self.assertEqual(main(args[:2] + [args[1], '--fail-on-loss']), 0)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as ex:
            main(args + ['-k', '0'])
        self.assertEqual(ex.exception.code, 2)


class Evidence(unittest.TestCase):
    def test_all_tie_orders(self):
        for n in range(1, 5):
            block = 'ABCD'[:n]
            orders = ['X' + ''.join(p) + 'Y' for p in permutations(block)]
            ordered = [('X', 3)] + [(c, 2) for c in block] + [('Y', 1)]
            for k in range(1, n + 4):
                for size in (1, 2, 3):
                    for needed in combinations(orders[0] + 'Z', size):
                        a = view(set(needed), ordered, k)
                        all_orders = [set(needed).issubset(s[:k]) for s in orders]
                        self.assertEqual(a['certain'], all(all_orders))
                        self.assertEqual(a['possible'], any(all_orders))

    def test_tfidf(self):
        rows = list(rank({'Z': 'a', 'Y': 'a', 'B': 'b'}, {'X': 'a a', 'Q': 'unknown'}))
        self.assertEqual(rows, ['X Q0 Y 1 1.000000000000 tfidf\n', 'X Q0 Z 2 1.000000000000 tfidf\n'])

    def test_example_pairs(self):
        key = read_key(ROOT / 'qrels/test.tsv')
        a, b = [read_run(ROOT / name, key) for name in ('tfidf.trec', 'bm25.trec')]
        self.assertEqual(compare(key, a, b, 2)['groups']['forced_loss'], ['P6477'])
        r = compare(key, a, b, 3)
        self.assertEqual((r['before']['complete'], r['after']['complete']), (32, 35))
        self.assertEqual(r['groups']['forced_gain'], ['P8460', 'P9601'])
        self.assertEqual(r['groups']['loss'], [])
        rev = compare(key, opposite(a), opposite(b), 3)
        self.assertEqual(len(rev['groups']['gain']), 2)
        self.assertEqual(compare(key, b, a, 3)['groups']['loss'], r['groups']['gain'])

    def test_reproduction(self):
        for f, b in build(ROOT).items():
            self.assertEqual(b, (ROOT / f).read_bytes())


if __name__ == '__main__':
    unittest.main()
