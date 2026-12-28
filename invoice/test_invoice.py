"""Independent checks for the fixed five-event exercise. No network or package installs."""
import contextlib
import csv
import hashlib
import io
from itertools import permutations
from pathlib import Path
import tempfile
import unittest

import invoice

HERE = Path(__file__).resolve().parent


class Evidence(unittest.TestCase):
    def test_orders_without_slot_selection(self):
        universe = set()
        for retry in 'RD':
            for order in permutations('CAQS' + retry):
                text = ''.join(order)
                if text.index('C') < text.index('A') and text.index('Q') < text.index('S') < text.index(retry):
                    universe.add(text)
        self.assertEqual(len(universe), 20)
        self.assertEqual(universe, {row['order'] for row in invoice.experiment()})

    def test_all_permutations(self):
        # A separate event-by-event interpretation, without using positional comparisons.
        for retry in 'RD':
            for order in permutations('CAQS' + retry):
                seen = set()
                sent = 0
                waited = {}
                invalid = False
                for event in order:
                    required = dict(A='C', S='Q', R='S', D='S').get(event)
                    if required and required not in seen:
                        invalid = True
                    waited[event] = 'A' in seen
                    sent += event in 'SD'
                    seen.add(event)
                code = ''.join(order)
                with self.subTest(code=code):
                    if invalid:
                        self.assertRaises(ValueError, invoice.assess, code)
                    else:
                        row = invoice.assess(code)
                        self.assertEqual(row['queue_waited'], waited['Q'])
                        self.assertEqual(row['send_waited'], waited['S'])
                        self.assertEqual(row['sends'], sent)
                        self.assertEqual(row['one_send_after_approval'], sent == 1 and waited['S'])
                        self.assertEqual(row['full_rule'], sent == 1 and waited['Q'])
                        self.assertEqual(row, invoice.check(invoice.trace(code)))

    def test_counts(self):
        rows = list(invoice.experiment())
        self.assertEqual(len({r['run'] for r in rows}), 20)
        self.assertEqual(sum(r['sends'] == 1 for r in rows), 10)
        self.assertEqual(sum(r['screen_usd'] == 900 for r in rows), 20)
        self.assertEqual([r['run'] for r in rows if r['one_send_after_approval']], ['01A', '02A', '05A'])
        self.assertEqual([r['run'] for r in rows if r['full_rule']], ['01A'])

    def test_replays(self):
        rows = list(invoice.experiment())
        for a, b in zip(rows[::2], rows[1::2]):
            self.assertEqual(a['order'].replace('R', 'D'), b['order'])
            self.assertEqual(a['queue_waited'], b['queue_waited'])
            self.assertEqual(a['send_waited'], b['send_waited'])
            self.assertEqual(b['full_rule'], 0)

    def test_archive_table(self):
        self.assertEqual((HERE / 'histories.csv').read_text('utf-8'), invoice.table())

    def test_examples(self):
        examples = list((HERE / 'examples').glob('*.csv'))
        self.assertEqual(len(examples), 4)
        for f in examples:
            code = f.stem.split('-')[-1]
            self.assertEqual(invoice.check(f.read_text('utf-8')), invoice.assess(code))

    def test_edited_fields_do_not_pass(self):
        lines = list(csv.reader(io.StringIO(invoice.trace('CAQSR'))))
        for i in range(len(lines)):
            for j in range(len(lines[0])):
                changed = [r[:] for r in lines]
                changed[i][j] += 'X'
                with self.subTest(i=i, j=j):
                    self.assertRaises(ValueError, invoice.check, invoice.render(changed[0], changed[1:]))

    def test_missing_extra_reordered_or_unknown(self):
        data = invoice.trace('CAQSR')
        lines = data.splitlines(keepends=True)
        for raw in [data + lines[-1], data.replace('Reviewer-B', 'Reviewer-A'),
                    data.replace('900', '1080'), data.replace('R3', 'R1'),
                    data.replace('sent', 'queued'), data.replace('E1', 'E2'),
                    data + '\0', data + 'x' * 4097, data.replace('suppressed', 'sent'),
                    data.replace('I9', 'J9', 1), data.replace('step,', 'step,step,'),
                    data.replace('3,', '03,', 1), '', data + '\n', 'step\n"a,b',
                    ''.join(lines[:1] + lines[2:4] + lines[1:2] + lines[4:])]:
            self.assertRaises((ValueError, csv.Error), invoice.check, raw)
        for line in lines:
            self.assertRaises(ValueError, invoice.check, data.replace(line, ''))

    def test_incomplete_or_impossible(self):
        for value in (None, '', ['C', 'A', 'Q', 'S', 'R'], 'ACQSR', 'CASQR', 'CAQRS', 'CCQSR',
                      'CAQSRD', 'CAQS', 'CAQS?', 'CAQRR', 'CAAQS', 'CAQDS', 'caqsr'):
            self.assertRaises(ValueError, invoice.assess, value)

    def test_full_export(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(invoice.main([]), 0)
        self.assertEqual(out.getvalue(), invoice.table())

    def test_exit_status(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / 'case.csv'
            for payload, status in [(invoice.trace('CAQSR').encode('utf-8-sig'), 0),
                                    (invoice.trace('CQASR').encode(), 1),
                                    (invoice.trace('CAQSD').encode(), 1),
                                    (invoice.trace('CQSAR').encode(), 1),
                                    (b'\xff', 2), (b'X' * 4097, 2), (b'', 2)]:
                f.write_bytes(payload)
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(invoice.main([str(f)]), status)
                self.assertIn(['Full rule MET', 'Full rule MISSED', 'NO VERDICT'][status], out.getvalue())
            f.unlink()
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(invoice.main([str(f)]), 2)

    def test_line_endings(self):
        for code in invoice.orders():
            raw = invoice.trace(code).replace('\n', '\r\n')
            self.assertEqual(invoice.check(raw), invoice.assess(code))

    def test_published_hashes_when_present(self):
        manifest = HERE / 'SHA256SUMS'
        if manifest.is_file():
            for line in manifest.read_text('utf-8').splitlines():
                digest, file = line.split('  ')
                path = (HERE / file).resolve()
                self.assertIn(HERE, path.parents)
                self.assertEqual(digest, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == '__main__':
    unittest.main()
