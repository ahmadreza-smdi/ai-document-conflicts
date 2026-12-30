import csv
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import overlap as o


class KeyChecks(unittest.TestCase):
    def setUp(self):
        self.a, self.b = [list(o.csv_rows((o.HERE / n).read_text(encoding='utf-8')))
                          for n in ('example-a.csv', 'example-b.csv')]

    def test_examples(self):
        self.assertEqual(o.measure([o.index(self.a), o.index(self.b)]),
                         dict(entries=6, distinct=4, excess=2, shared=2))

    def test_order_does_not_change_membership(self):
        self.assertEqual(o.measure([o.index(self.a), o.index(self.b)]),
                         o.measure([o.index(self.b[::-1]), o.index(self.a[::-1])]))

    def test_one_component_distinguishes_runs(self):
        row = self.a[0]
        for name in o.COLUMNS[:-1]:
            with self.subTest(field=name):
                other = {**row, name: row[name] + '2'}
                self.assertEqual(o.measure([o.index([row]), o.index([other])])['distinct'], 2)

    def test_disagreement(self):
        with self.assertRaisesRegex(ValueError, 'Conflicting grades'):
            o.compare([o.index(self.a), o.index([{**self.a[0], 'grade': 'OTHER'}])])

    def test_no_duplicates_within_file(self):
        with self.assertRaisesRegex(ValueError, 'Repeated reply key'):
            o.index([*self.a, self.a[0]])

    def test_inputs(self):
        for value in ('', ' ', ' 1', '1 ', 'a\nb', 'a\tb'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                o.index([{**self.a[0], 'run': value}])
        for bad in [[], [{}], [{**self.a[0], 'more': 'extra'}]]:
            with self.assertRaises(ValueError):
                o.index(bad)

    def test_bad_csv(self):
        for text in ('', 'a,a\n1,1', 'a,\n1,2', 'a,b\n1', 'a\n1,2', 'a,b\n\n', 'a,b\n"abc'):
            with self.assertRaises((ValueError, csv.Error)):
                list(o.csv_rows(text))

    def test_need_two(self):
        for items in ([], [o.index(self.a)], [o.index(self.a), {}]):
            with self.assertRaises(ValueError):
                o.measure(items)

    def test_three_copies(self):
        self.assertEqual(o.measure([o.index(self.a)] * 3),
                         dict(entries=9, distinct=3, excess=6, shared=3))

    def test_literal_identifiers(self):
        row = self.a[0]
        self.assertEqual(len(o.index([row, {**row, 'case_id': '0' + row['case_id']}])), 2)


class PublicReports(unittest.TestCase):
    def test_tables(self):
        for name, result in o.tables().items():
            self.assertEqual(o.encode(result), (o.HERE / name).read_bytes())

    def test_selection(self):
        reports, _, _, _ = o.read_public()
        self.assertEqual(reports['trial'], reports['sql'])
        self.assertLess(reports['promptfoo'].items(), reports['dashboard'].items())
        self.assertEqual(o.measure(list(reports.values())),
                         dict(entries=1575, distinct=540, excess=1035, shared=540))

    def test_weighting(self):
        t = o.tables()
        self.assertEqual([(r['warnings'], r['denominator']) for r in t['warnings.csv']],
                         [(245, 324), (873, 1143), (138, 171), (107, 153)])
        self.assertEqual(o.Counter(r['reports'] for r in t['replies.csv']), {2: 216, 3: 153, 4: 171})
        self.assertEqual(len(t['pairs.csv']), 6)

    def test_one_reply(self):
        item, = [r for r in o.tables()['replies.csv'] if r['case_id'] == 'P1108'
                 and r['system'] == 'gpt-6.2-sol' and r['request'] == 'ordinary']
        self.assertEqual(item['grade'], 'MENTION')
        self.assertEqual([item[k + '_row'] for k in o.INPUTS], [182, 62, 2, 3])

    def test_wrong_archive(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / 'test.zip'
            bad.write_bytes(b'wrong input')
            with self.assertRaisesRegex(ValueError, 'original study ZIP'):
                o.tables(bad)

    def test_missing_batch(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for n in [*o.INPUTS.values(), 'answers.jsonl']:
                target = root / n
                target.parent.mkdir(exist_ok=True)
                b = (o.ROOT / n).read_bytes()
                if n == o.INPUTS['trial']:
                    b = b'\n'.join(b.splitlines()[:-60]) + b'\n'
                target.write_bytes(b)
            with mock.patch.object(o, 'ROOT', root):
                with self.assertRaisesRegex(ValueError, 'Incomplete first runs'):
                    o.tables()


if __name__ == '__main__':
    unittest.main()
