"""Replay Ahmadreza Samadi's document evaluation on a local SQLite or DuckDB database."""
import argparse
import csv
import hashlib
import io
import itertools
import json
from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
MODELS = ('gpt-6-luna', 'gpt-6.2-sol', 'gpt-6.3-astra')
REQUESTS = ('ordinary', 'sentence', 'steps')
DIGESTS = {
    'answers.jsonl': '83263b66aa30d5dedf588022ed6954656e31b8e10ff06e25afed77c1aa4989af',
    'trial/first-pass.csv': 'ff83afc596a12a1b25a9688468b35a5ab629cddb9a997542a6021c6a31b3ebb2',
}
KEY = ('system_name', 'request_type', 'run_id', 'case_id')
DEFINITIONS = {
    'cases': """case_id VARCHAR PRIMARY KEY, kind VARCHAR NOT NULL
              CHECK (kind IN ('conflict','clean','explained')),
              evidence_expected INTEGER NOT NULL CHECK (evidence_expected > 0)""",
    'expected': """system_name VARCHAR NOT NULL, request_type VARCHAR NOT NULL, run_id INTEGER NOT NULL,
                 case_id VARCHAR NOT NULL, PRIMARY KEY (system_name, request_type, run_id, case_id)""",
    'replies': """system_name VARCHAR, request_type VARCHAR, run_id INTEGER,
                case_id VARCHAR, grade VARCHAR""",
    'evidence': """case_id VARCHAR, proof_no INTEGER, document_name VARCHAR NOT NULL""",
}


def source(path):
    raw = (PROJECT / path).read_bytes()
    # The originals may have been checked out with Windows line endings.
    raw = raw.replace(b'\r\n', b'\n')
    if hashlib.sha256(raw).hexdigest() != DIGESTS[path]:
        raise ValueError(f'The published source has changed: {path}')
    return raw.decode('utf-8')


def data():
    keys = [json.loads(row) for row in source('answers.jsonl').splitlines()]
    cases = [(k['id'], k['truth'], len(k['proof'])) for k in keys]
    evidence = [(k['id'], i, s['document']) for k in keys for i, s in enumerate(k['proof'], 1)]
    if len(cases) != 60 or len({c[0] for c in cases}) != 60 or len(evidence) != 145:
        raise ValueError('Check the case list and proof lines')
    expected = list(itertools.product(MODELS, REQUESTS, [1], sorted(c[0] for c in cases)))
    grades = csv.DictReader(io.StringIO(source('trial/first-pass.csv')))
    replies = [(r['system'], r['condition'], int(r['repeat']), r['id'], r['code']) for r in grades]
    return dict(cases=cases, expected=expected, replies=replies, evidence=evidence)


def connect(engine='sqlite'):
    if engine == 'sqlite':
        return sqlite3.connect(':memory:')
    if engine == 'duckdb':
        import duckdb
        return duckdb.connect(':memory:', config={'enable_external_access': False})
    raise ValueError('Choose sqlite or duckdb')


def load(db, tables):
    for name, spec in DEFINITIONS.items():
        db.execute(f'CREATE TABLE {name} ({spec})')
        values = tables[name]
        if values:
            marks = ','.join('?' for _ in values[0])
            db.executemany(f'INSERT INTO {name} VALUES ({marks})', values)


def sql(name):
    if name not in ('check', 'score', 'trace'):
        raise ValueError('Unknown query')
    return (HERE / (name + '.sql')).read_text(encoding='utf-8')


def checked(db, query='score'):
    errors = db.execute(sql('check')).fetchall()
    if errors:
        raise ValueError(f'Score withheld. Found {len(errors)} issue(s). First issue {errors[0]}')
    cursor = db.execute(sql(query))
    fields = [v[0] for v in cursor.description]
    return [dict(zip(fields, row)) for row in cursor.fetchall()]


def run(engine='sqlite', query='score'):
    db = connect(engine)
    try:
        load(db, data())
        return checked(db, query)
    finally:
        db.close()


def as_csv(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', choices=['sqlite', 'duckdb'], default='sqlite')
    parser.add_argument('--table', choices=['score', 'trace'], default='score')
    args = parser.parse_args()
    print(as_csv(run(args.engine, args.table)), end='')


if __name__ == '__main__':
    main()
