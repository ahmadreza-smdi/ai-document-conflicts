"""Convert the frozen cases into a BEIR-format test set. No search or model calls."""
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PINS = {
    'packs.jsonl': '7a8abe03dfe66c2e7bf823adfb7ca8abdf66de8741db5a265267cfe265d76c55',
    'answers.jsonl': '83263b66aa30d5dedf588022ed6954656e31b8e10ff06e25afed77c1aa4989af',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(rows, sep=','):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, list(rows[0]), delimiter=sep, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode('utf-8')


def lines(items):
    return ''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in items).encode('utf-8')


def source(folder, name):
    b = (folder / name).read_bytes()
    require(sha256(b).hexdigest() == PINS[name], 'Check the source version of ' + name)
    rows = list(map(json.loads, b.splitlines()))
    require(len(rows) == len({x['id'] for x in rows}) == 60, 'Incomplete source')
    return {x['id']: x for x in rows}


def build(packs, answers):
    require(set(packs) == set(answers), 'Check case IDs')
    docs, queries, labels, groups = [], [], [], []
    for case, item in sorted(packs.items()):
        header, *records, question = item['prompt'].split('\n\n')
        business, code = header.removeprefix('Fictional business · ').split()
        require(case == code and len(records) in (2, 3, 4), 'Bad prompt ' + case)
        answer = answers[case]
        proof = {p['document'] for p in answer['proof']}
        parts = [r.split('\n', 1) for r in records]
        require(proof == {h for h, _ in parts} and len(proof) == len(parts), 'Check sources ' + case)
        for key in answer['proof']:
            require(key['line'] in dict(parts)[key['document']], 'Check evidence ' + case)
        queries.append({'_id': case, 'text': business + ' ' + question})
        groups.append(dict(case=case, business=business, kind=answer['truth'], records=len(parts)))
        for heading, body in parts:
            title = business + ' | ' + heading
            identity = 'd' + sha256((title + '\n' + body).encode()).hexdigest()[:16]
            docs.append({'_id': identity, 'title': title, 'text': body})
            labels.append({'query-id': case, 'corpus-id': identity, 'score': 1})
    require(len(docs) == len({x['_id'] for x in docs}) == 144, 'Duplicate or missing document')
    require(len(queries) == 60 and len({g['business'] for g in groups}) == 38, 'Check population')
    require(Counter(g['records'] for g in groups) == {2: 37, 3: 22, 4: 1}, 'Check file sizes')
    return {'corpus.jsonl': lines(sorted(docs, key=lambda x: x['_id'])),
            'queries.jsonl': lines(queries), 'qrels/test.tsv': table(labels, '\t'), 'cases.csv': table(groups)}


def export(folder):
    return build(source(folder, 'packs.jsonl'), source(folder, 'answers.jsonl'))


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('Usage: python3 prepare.py [original-study-folder]')
    generated = export(Path(sys.argv[1]) if len(sys.argv) == 2 else HERE.parent)
    for name, blob in generated.items():
        require(blob == (HERE / name).read_bytes(), 'Archive mismatch in ' + name)
    print('Matched 60 requests, 144 records, 144 source links and 60 case labels.')
