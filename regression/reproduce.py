"""Verify the comparison and rebuild both CSVs in memory, without a network connection."""
import csv
from hashlib import sha256
import io
from itertools import groupby
from pathlib import Path
import sys

from compare_runs import read_key, read_run, compare, need
from tfidf import reproduce

ROOT = Path(__file__).resolve().parent
DEPTHS = (1, 2, 3, 4, 5, 10)
HASHES = {
    'bm25.trec': 'f934ed45c8ea337cba8b2d823bba96663bac93eb0416a57f8daa1a8527cff8cb',
    'tfidf.trec': 'b667293a3d930ce0189ba001763b3494979b882d1ef7eb02e0359b552254cda9',
    'qrels/test.tsv': 'da5fdf6915199e9d111460fc7d0b9086622a94c9dad24b23f5aa59caa3b033b2',
    'queries.jsonl': '8c5861e5dcb0db78c24199ce928513f9f157b956106295c13bb9fba7a2fcf0af',
    'corpus.jsonl': '4bdb23bb129052750002d092a9fabf317fc1ba3ea6c4aa7f686345b07716f059',
}


def opposite(run):
    def reverse(ordered):
        return [r for _, block in groupby(ordered, key=lambda x: x[1])
                for r in sorted(block, reverse=True)]

    return {q: reverse(ordered) for q, ordered in run.items()}


def table(rows):
    out = io.StringIO(newline='')
    csvout = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    csvout.writeheader()
    csvout.writerows(rows)
    return out.getvalue().encode('utf-8')


def build(folder):
    for name, digest in HASHES.items():
        need(sha256((folder / name).read_bytes()).hexdigest() == digest, 'Check ' + name)
    need(reproduce(folder) == (folder / 'tfidf.trec').read_bytes(), 'TF-IDF differs')
    targets = read_key(folder / 'qrels/test.tsv')
    a, b = [read_run(folder / f'{m}.trec', targets) for m in ['tfidf', 'bm25']]
    summary, pairs = [], []
    for k in DEPTHS:
        report = compare(targets, a, b, k)
        alt = compare(targets, opposite(a), opposite(b), k)
        row = dict(k=k, questions=len(targets))
        for side, method in [('before', 'tfidf'), ('after', 'bm25')]:
            metrics = report[side]
            row[method + '_hits'] = metrics['hits']
            row[method + '_recall'] = round(metrics['mean_recall'], 9)
            row[method + '_complete'] = metrics['complete']
        for key, ids in report['groups'].items():
            row[key] = len(ids)
        for key in ('gain', 'loss'):
            row[key + '_ids'] = ' '.join(report['groups'][key])
            row['reverse_' + key] = len(alt['groups'][key])
        summary.append(row)
        for case in report['rows']:
            detail = dict(k=k, query=case['query'], state=case['state'],
                          required=' '.join(case['required']))
            for side, name in [('before', 'tfidf'), ('after', 'bm25')]:
                for field in ('shown', 'missing', 'matched', 'complete', 'possible', 'certain'):
                    value = case[side][field]
                    detail[name + '_' + field] = ' '.join(value) if isinstance(value, list) else int(value)
            for key in ('forced_gain', 'forced_loss'):
                detail[key] = int(case[key])
            pairs.append(detail)
    return {'summary.csv': table(summary), 'pairs.csv': table(pairs)}


if __name__ == '__main__':
    files = build(ROOT)
    for name, content in files.items():
        need((ROOT / name).read_bytes() == content, 'Different data in ' + name)
    if not sys.argv[1:]:
        print('Reproduced TF-IDF and all 360 comparisons against the published BM25 run.')
    elif len(sys.argv) == 2 and sys.argv[1] in files:
        sys.stdout.buffer.write(files[sys.argv[1]])
    else:
        raise SystemExit('Usage: python3 reproduce.py [summary.csv|pairs.csv]')
