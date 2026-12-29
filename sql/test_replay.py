"""Run python3 sql/test_replay.py. Optional --duckdb repeats the suite in DuckDB."""
from collections import Counter
import csv
import io
import sys
import unittest

import replay

ENGINE = 'sqlite'


class Checks(unittest.TestCase):
    def setUp(self):
        self.db = replay.connect(ENGINE)
        self.addCleanup(self.db.close)
        self.raw = replay.data()
        replay.load(self.db, self.raw)

    def rejected(self):
        with self.assertRaisesRegex(ValueError, 'Score withheld'):
            replay.checked(self.db)

    def test_denominators(self):
        self.assertEqual(len(self.raw['replies']), 540)
        self.assertEqual(len(self.raw['evidence']), 145)
        self.assertEqual(len({(r[0], r[2]) for r in self.raw['evidence']}), 144)
        trace = replay.checked(self.db, 'trace')
        self.assertEqual(len(trace), 540)
        self.assertEqual(sum(r['passage_rows'] for r in trace), 1305)
        self.assertEqual(sum(r['documents'] for r in trace), 1296)
        self.assertEqual(sum(r['kind'] == 'conflict' for r in trace), 324)
        repeated = {r['case_id'] for r in trace if r['documents'] != r['passage_rows']}
        self.assertEqual(repeated, {'P8262'})

    def test_expanded_join(self):
        joined = self.db.execute("""
            SELECT system_name, request_type, run_id, grade
            FROM replies JOIN evidence USING (case_id) JOIN cases USING (case_id)
            WHERE kind = 'conflict'""").fetchall()
        self.assertEqual(len(joined), 828)
        totals = Counter(row[:3] for row in joined)
        hits = Counter(row[:3] for row in joined if row[3] == 'WARN')
        for r in replay.checked(self.db):
            key = tuple(r[k] for k in replay.KEY[:3])
            self.assertEqual((r['passage_hits'], r['passage_rows']), (hits[key], totals[key]))

    def test_different_weight_same_grade(self):
        counts = {r['system_name']: r for r in replay.checked(self.db) if r['request_type'] == 'steps'}
        self.assertEqual(len(counts), 3)
        a, b = counts['gpt-6-luna'], counts['gpt-6.2-sol']
        for r in (a, b):
            self.assertEqual((r['clear_replies'], r['replies'], r['reply_90']), (32, 36, 'no'))
            self.assertEqual((r['document_rows'], r['passage_rows']), (91, 92))
        self.assertEqual((a['passage_hits'], b['passage_hits']), (83, 82))
        self.assertEqual((a['passage_90'], b['passage_90']), ('yes', 'no'))
        self.assertEqual((a['document_hits'], b['document_hits']), (82, 81))

    def test_csv(self):
        for name in ('trace', 'score'):
            actual = replay.as_csv(replay.checked(self.db, name))
            self.assertEqual(actual, (replay.HERE / (name+'.csv')).read_text(encoding='utf-8'))
            self.assertEqual(len(list(csv.DictReader(io.StringIO(actual)))), 540 if name == 'trace' else 9)

    def test_equal_counts_hide_a_missing_key(self):
        self.db.execute("DELETE FROM replies WHERE case_id='P1108' AND request_type='steps' AND system_name='gpt-6-luna'")
        self.db.execute("INSERT INTO replies SELECT * FROM replies WHERE case_id='P2097' AND request_type='steps' AND system_name='gpt-6-luna'")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM replies").fetchone()[0], 540)
        self.assertEqual(len(self.db.execute(replay.sql('check')).fetchall()), 2)
        self.rejected()

    def test_missing_batch(self):
        self.db.execute("DELETE FROM replies WHERE request_type='steps' AND system_name='gpt-6-luna'")
        self.rejected()

    def test_extra_run(self):
        self.db.execute("UPDATE replies SET run_id=2 WHERE case_id='P1108'")
        self.rejected()

    def test_wrong_grade(self):
        self.db.execute("UPDATE replies SET grade='OK' WHERE case_id='P1108'")
        self.rejected()

    def test_missing_grade(self):
        self.db.execute("UPDATE replies SET grade=NULL WHERE case_id='P2097'")
        self.rejected()

    def test_unexpected_case(self):
        self.db.execute("INSERT INTO cases VALUES ('NEW','conflict',2)")
        self.db.execute("INSERT INTO evidence VALUES ('NEW',1,'A'),('NEW',2,'B')")
        self.rejected()

    def test_orphan_evidence(self):
        self.db.execute("INSERT INTO evidence VALUES ('NEW',1,'A')")
        self.rejected()

    def test_proof_number_repeated(self):
        self.db.execute("UPDATE evidence SET proof_no=1 WHERE case_id='P8262'")
        self.rejected()

    def test_proof_number_missing(self):
        self.db.execute("DELETE FROM evidence WHERE case_id='P8262' AND proof_no=2")
        self.rejected()

    def test_missing_case(self):
        self.db.execute("DELETE FROM cases WHERE case_id='P8262'")
        self.rejected()


if __name__ == '__main__':
    if '--duckdb' in sys.argv:
        sys.argv.remove('--duckdb')
        ENGINE = 'duckdb'
    unittest.main()
