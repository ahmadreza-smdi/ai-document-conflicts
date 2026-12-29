"""Regression tests for the fixture, score accounting and run validation."""
from itertools import permutations
import unittest

import evaluate as e


class RetrievalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = e.load()
        cls.docs, cls.queries, cls.cases, cls.wanted = cls.data
        cls.ranking = e.baseline(cls.docs, cls.queries)
        cls.detail = list(e.evaluate(cls.data, cls.ranking))
        cls.summary = {(x['policy'], x['k'], x['group']): x for x in e.summarize(cls.detail)}

    def test_population(self):
        self.assertEqual(len(self.queries), 60)
        self.assertEqual(set.union(*self.wanted.values()), self.docs.keys())
        self.assertEqual(sum(map(len, self.wanted.values())), len(self.docs))
        self.assertEqual(len(self.docs), 144)
        self.assertEqual(len(self.detail), 1080)
        self.assertEqual(len(self.summary), 108)

    def test_no_case_id_in_request_or_document(self):
        for x in self.docs.values():
            self.assertNotRegex(x['title'] + x['text'], r'P[0-9]{4}')
            self.assertEqual(set(x), {'_id', 'title', 'text'})
        for x in self.queries.values():
            self.assertNotRegex(x['text'], r'P[0-9]{4}')
            self.assertEqual(set(x), {'_id', 'text'})

    def test_saved_files(self):
        with (e.HERE / 'bm25.trec').open(encoding='utf-8') as f:
            saved = e.parse(f, self.docs, self.queries)
        self.assertEqual(sum(map(len, saved.values())), 1732)
        for q in saved:
            self.assertEqual([d for d, _ in saved[q]], [d for d, _ in self.ranking[q]])
        self.assertEqual(list(e.evaluate(self.data, saved)), self.detail)
        for n in ('summary.csv', 'results.csv'):
            self.assertEqual(e.outputs(self.data, self.ranking)[n], (e.HERE / n).read_bytes())

    def test_top_three(self):
        for p, hits, full, other, low, high in [
            ('global', 58, 35, 69, 34, 35), ('after', 58, 35, 13, 34, 35), ('before', 59, 47, 40, 47, 47)
        ]:
            x = self.summary[p, 3, 'all']
            self.assertEqual((x['hit'], x['complete'], x['other_case'], x['minimum'], x['maximum']),
                             (hits, full, other, low, high))
            self.assertEqual(self.summary[p, 3, 'fits']['questions'], 59)
            self.assertEqual(self.summary[p, 3, 'fits']['complete'], full)

    def test_names_and_cases(self):
        self.assertEqual(self.summary['before', 3, 'unique']['complete'], 23)
        self.assertEqual(self.summary['before', 3, 'shared']['complete'], 24)
        self.assertEqual(self.summary['global', 3, 'conflict']['complete'], 20)
        self.assertEqual(self.summary['global', 3, 'controls']['complete'], 15)

    def test_known_examples(self):
        for q, head, rank in [('P1108', 'Signed quote K90', 5), ('P1211', 'Meal policy H33', 4)]:
            doc = self.ranking[q][rank - 1][0]
            self.assertTrue(self.docs[doc]['title'].endswith(head))
            self.assertIn(doc, self.wanted[q])
        self.assertEqual([r['complete'] for r in self.detail if r['case'] == 'P1108' and r['k'] == 3],
                         [0, 0, 1])

    def test_accounting(self):
        for row in self.summary.values():
            self.assertEqual(row['hit'], row['partial'] + row['complete'])
            self.assertEqual(row['questions'], row['hit'] + row['misses'])
            self.assertEqual(row['shown'], row['matched'] + row['other_case'])
            self.assertLessEqual(row['other_name'], row['other_case'])
            self.assertLessEqual(row['minimum'], row['complete'])
            self.assertGreaterEqual(row['maximum'], row['complete'])

    def test_paired_results(self):
        for k in e.DEPTHS:
            for q in self.queries:
                a, b, c = [x for x in self.detail if x['k'] == k and x['case'] == q]
                self.assertEqual(a['missing_ids'], b['missing_ids'])
                self.assertEqual([b['other_name'], c['other_name']], [0, 0])
                self.assertLessEqual(set(c['missing_ids'].split()), set(a['missing_ids'].split()))

    def test_tie_bounds(self):
        for k in range(1, 7):
            for target in [set('ac'), set('ab'), set('bcd'), set('ae'), set('af')]:
                possible = []
                for p in permutations('bcd'):
                    run = [('a', 5)] + [(x, 2) for x in p] + [('e', 0)]
                    possible.append(int(target <= {d for d, _ in run[:k]}))
                self.assertEqual(e.limits(run, target, k), (min(possible), max(possible)))
        self.assertEqual(e.limits([], {'a'}, 1), (0, 0))

    def test_alternate_order(self):
        run = {q: sorted(r, key=lambda x: (x[1], x[0]), reverse=True) for q, r in self.ranking.items()}
        other = list(e.evaluate(self.data, run, ('global',), (3,)))
        self.assertEqual(sum(x['complete'] for x in other), 34)
        self.assertEqual([x['case'] for x in other if x['minimum'] != x['maximum']], ['P8891'])

    def test_invalid_runs(self):
        one = 'q Q0 d 1 4 A'
        for bad in ['', 'z Q0 d 1 4 A', 'q Q0 x 1 4 A', 'q Q0 d 1 NaN A', 'q Q0 d 0 1 A',
                    'q Q0 d 2 1 A', 'q d 1 1 A', 'q Q0 d 1 inf A', one + '\nq Q0 d 2 1 A',
                    one + '\nq Q0 e 1 1 A', one + '\nq Q0 e 2 1 B', one + '\nq Q0 e 2 7 A']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                e.parse(bad.splitlines(), {'d', 'e'}, {'q'})

    def test_score_tie_and_missing(self):
        lines = ['q Q0 e 1 3 x', 'q Q0 d 2 3 x']
        with self.assertRaises(ValueError):
            e.parse(lines, {'d', 'e'}, {'q', 'r'})
        a = e.parse(lines, {'d', 'e'}, {'q', 'r'}, allow_missing=True)
        self.assertEqual(a, {'q': [('d', 3), ('e', 3)], 'r': []})

    def test_no_answers(self):
        run = {q: [] for q in self.queries}
        with self.assertRaises(ValueError):
            list(e.evaluate(self.data, run, depths=(0,)))
        rows = list(e.evaluate(self.data, run, ('global',), (3,)))
        self.assertEqual(len(rows), 60)
        self.assertTrue(all(x['hit'] == x['matched'] == x['shown'] == x['complete'] == 0 for x in rows))


if __name__ == '__main__':
    unittest.main()
