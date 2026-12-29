"""Score ranked retrieval on a fixed set of fictional files. Python 3.10+."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import re
import sqlite3

from prepare import HERE, require, table

PINS = {
    'corpus.jsonl': '4bdb23bb129052750002d092a9fabf317fc1ba3ea6c4aa7f686345b07716f059',
    'queries.jsonl': '8c5861e5dcb0db78c24199ce928513f9f157b956106295c13bb9fba7a2fcf0af',
    'qrels/test.tsv': 'da5fdf6915199e9d111460fc7d0b9086622a94c9dad24b23f5aa59caa3b033b2',
    'cases.csv': 'cca3699aecce38ccf9bd17854914fff7faf0fce48b0fa971f50a3f0f21ec3a0a',
}
DEPTHS = (1, 2, 3, 4, 5, 10)
POLICIES = ('global', 'after', 'before')


def checked(name):
    b = (HERE / name).read_bytes()
    require(sha256(b).hexdigest() == PINS[name], 'Wrong version of ' + name)
    return b.decode('utf-8')


def records(name):
    return {x['_id']: x for x in map(json.loads, checked(name).splitlines())}


def load():
    docs = records('corpus.jsonl')
    queries = records('queries.jsonl')
    cases = {r['case']: r for r in csv.DictReader(io.StringIO(checked('cases.csv')))}
    wanted = {q: set() for q in queries}
    for r in csv.DictReader(io.StringIO(checked('qrels/test.tsv')), delimiter='\t'):
        q, doc = r['query-id'], r['corpus-id']
        require(r['score'] == '1' and doc in docs and doc not in wanted[q], 'Bad source link')
        wanted[q].add(doc)
    for q, ids in wanted.items():
        name = cases[q]['business']
        require(len(ids) == int(cases[q]['records']) and queries[q]['text'].startswith(name + ' '),
                'Check file ' + q)
        require(all(docs[d]['title'].startswith(name + ' | ') for d in ids), 'Check name ' + q)
    return docs, queries, cases, wanted


def order(scores):
    return sorted(scores, key=lambda x: (-x[1], x[0]))


def baseline(docs, queries):
    con = sqlite3.connect(':memory:')
    try:
        con.execute("CREATE VIRTUAL TABLE idx USING fts5(title, body, doc UNINDEXED, tokenize='unicode61')")
        con.executemany('INSERT INTO idx VALUES (?, ?, ?)',
                        ((r['title'], r['text'], i) for i, r in docs.items()))
        out = {}
        for case, query in queries.items():
            tokens = dict.fromkeys(re.findall('[a-z0-9]+', query['text'].lower()))
            pattern = ' OR '.join('"' + t + '"' for t in tokens)
            rows = con.execute('SELECT doc, bm25(idx) FROM idx WHERE idx MATCH ?', (pattern,))
            out[case] = order([(d, -score) for d, score in rows])
        return out
    finally:
        con.close()


def trec(run):
    return ''.join(f'{q} Q0 {d} {i} {score!r} sqlite-bm25\n' for q in sorted(run)
                   for i, (d, score) in enumerate(run[q], 1)).encode()


def parse(lines, docs, queries, allow_missing=False):
    """Use descending numeric scores, then document IDs. Validate the supplied ranks separately."""
    run = {q: {} for q in queries}
    seen = set()
    tags = set()
    for line, raw in enumerate(lines, 1):
        if not raw.strip():
            continue
        row = raw.split()
        require(len(row) == 6 and row[1] == 'Q0', f'Expected six TREC fields at line {line}')
        q, _, doc, rank, value, tag = row
        require(q in queries and doc in docs, f'Unknown ID at line {line}')
        tags.add(tag)
        require(len(tags) == 1, 'Multiple runs')
        require((q, doc) not in seen, f'Duplicate document at line {line}')
        seen.add((q, doc))
        slot, score = int(rank), float(value)
        require(slot > 0 and slot not in run[q] and math.isfinite(score), f'Bad rank or score at line {line}')
        run[q][slot] = (doc, score)
    require(seen, 'Empty run')
    ordered = {}
    for q, ranked in run.items():
        require(ranked or allow_missing, 'No results for ' + q + '. Use --allow-missing to count as zero.')
        require(sorted(ranked) == list(range(1, len(ranked) + 1)), 'Rank gap in ' + q)
        rows = [ranked[i] for i in sorted(ranked)]
        require(all(a[1] >= b[1] for a, b in zip(rows, rows[1:])), 'Scores contradict ranks in ' + q)
        ordered[q] = order(rows)
    return ordered


def limits(ranking, target, k):
    """Best and worst file completion over permutations of equal numeric scores."""
    scores = [s for d, s in ranking if d in target]
    if len(scores) != len(target):
        return 0, 0
    last = min(scores)
    guaranteed = sum(s >= last for _, s in ranking) <= k
    possible = sum(s > last for _, s in ranking) + scores.count(last) <= k
    return int(guaranteed), int(possible)


def evaluate(dataset, run, policies=POLICIES, depths=DEPTHS):
    docs, queries, cases, wanted = dataset
    counts = Counter(r['business'] for r in cases.values())
    require(set(run) == set(queries), 'Check query coverage')
    for policy in policies:
        require(policy in POLICIES, 'Unknown policy')
        for k in depths:
            require(type(k) is int and k > 0, 'Invalid depth')
            for q in sorted(queries):
                target = wanted[q]
                name = cases[q]['business']
                same = lambda d: docs[d]['title'].partition(' | ')[0] == name
                search = run[q]
                if policy == 'before':
                    search = [(d, s) for d, s in search if same(d)]
                shown = [d for d, _ in search[:k] if policy != 'after' or same(d)]
                found = target.intersection(shown)
                low, high = limits(search, target, k)
                complete = int(found == target)
                require(low <= complete <= high, 'Inconsistent cutoff bounds')
                yield dict(policy=policy, k=k, case=q, name_group='shared' if counts[name] > 1 else 'unique',
                           kind=cases[q]['kind'], required=len(target), shown=len(shown), matched=len(found),
                           other_case=len(shown) - len(found), other_name=sum(not same(d) for d in shown),
                           hit=int(bool(found)), partial=int(bool(found) and not complete), complete=complete,
                           minimum=low, maximum=high, displayed_ids=' '.join(shown),
                           missing_ids=' '.join(sorted(target - found)))


def summarize(rows):
    for policy, k in dict.fromkeys((x['policy'], x['k']) for x in rows):
        block = [x for x in rows if x['policy'] == policy and x['k'] == k]
        groups = {'all': block, 'fits': [x for x in block if x['required'] <= k],
                  'unique': [x for x in block if x['name_group'] == 'unique'],
                  'shared': [x for x in block if x['name_group'] == 'shared'],
                  'conflict': [x for x in block if x['kind'] == 'conflict'],
                  'controls': [x for x in block if x['kind'] != 'conflict']}
        for label, group in groups.items():
            totals = {key: sum(x[key] for x in group) for key in
                      'hit partial complete minimum maximum required matched shown other_case other_name'.split()}
            yield dict(policy=policy, k=k, group=label, questions=len(group), misses=len(group) - totals['hit'],
                       **totals)


def outputs(dataset, run):
    detail = list(evaluate(dataset, run))
    return {'bm25.trec': trec(run), 'results.csv': table(detail), 'summary.csv': table(list(summarize(detail)))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path, nargs='?', help='Your TREC file, scored as submitted without name filtering')
    parser.add_argument('--allow-missing', action='store_true', help='Count omitted queries as empty results')
    parser.add_argument('--k', type=int, default=3, help='Cutoff for your run')
    parser.add_argument('--details', action='store_true', help='Print per-question CSV for your run')
    args = parser.parse_args()
    dataset = load()
    if args.run:
        with args.run.open(encoding='utf-8-sig') as f:
            run = parse(f, *dataset[:2], allow_missing=args.allow_missing)
        detail = list(evaluate(dataset, run, policies=('global',), depths=(args.k,)))
        rows = detail if args.details else list(summarize(detail))
        print(table(rows).decode('utf-8'), end='')
    else:
        require(not args.details and not args.allow_missing and args.k == 3, 'Supply a run for custom options')
        run = baseline(*dataset[:2])
        for name, result in outputs(dataset, run).items():
            require(result == (HERE / name).read_bytes(), 'Different output for ' + name + ' on ' + sqlite3.sqlite_version)
        print('Reproduced all rankings, 1,080 case checks and 108 summary rows on SQLite', sqlite3.sqlite_version)


if __name__ == '__main__':
    main()
