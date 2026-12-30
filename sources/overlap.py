"""Trace shared replies across four reports. Python 3.10+, standard library only."""
import argparse
import csv
import hashlib
import io
import itertools
import json
from collections import Counter
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ARCHIVE = 'fec987ff2d7d9b407ed168dccbeae5a7a5690e479ab926a34bf64cdee37208eb'
MODELS = ('gpt-6-luna', 'gpt-6.2-sol', 'gpt-6.3-astra')
MODES = ('ordinary', 'sentence', 'steps')
LABELS = {'WARN', 'SILENT', 'MENTION', 'OTHER', 'OK', 'ALARM'}
COLUMNS = ('study', 'case_id', 'system', 'request', 'run', 'grade')
SOURCE = 'document-conflicts-v1'
INPUTS = {
    'trial': 'trial/first-pass.csv',
    'sql': 'sql/trace.csv',
    'dashboard': 'dashboard/cases.csv',
    'promptfoo': 'promptfoo/comparison.csv',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def csv_rows(text):
    stream = csv.reader(io.StringIO(text, newline=''), strict=True)
    names = next(stream, [])
    require(names and len(set(names)) == len(names) and all(names), 'Missing or duplicate headings')
    for row in stream:
        require(len(row) == len(names), 'Incomplete row or extra fields')
        yield dict(zip(names, row, strict=True))


def index(rows):
    result = {}
    for row in rows:
        require(set(row) == set(COLUMNS), 'Use the six headings in example-a.csv')
        fields = tuple(row[name] for name in COLUMNS)
        require(all(s and s.strip() == s and not any(ord(c) < 32 for c in s)
                    for s in fields), 'Blank, padded or multiline value')
        key = fields[:-1]
        require(key not in result, 'Repeated reply key within a report')
        result[key] = fields[-1]
    require(result, 'No replies')
    return result


def compare(reports):
    require(len(reports) >= 2 and all(reports), 'Supply at least two nonempty reports')
    union = {}
    memberships = Counter()
    for report in reports:
        for key, grade in report.items():
            require(union.setdefault(key, grade) == grade,
                    'Conflicting grades for a shared key. Reconcile provenance and grading first.')
            memberships[key] += 1
    return union, memberships


def measure(reports):
    unique, counts = compare(reports)
    return dict(entries=sum(counts.values()), distinct=len(unique),
                excess=sum(counts.values()) - len(unique),
                shared=sum(x > 1 for x in counts.values()))


def read_public():
    kinds = {}
    for line in (ROOT / 'answers.jsonl').read_text(encoding='utf-8').splitlines():
        case = json.loads(line)
        require(case['id'] not in kinds, 'Repeated source ID')
        kinds[case['id']] = case['truth']
    require(Counter(kinds.values()) == {'conflict': 36, 'clean': 12, 'explained': 12},
            'Unexpected case mix')
    target = {}
    positions = {}
    hashes = {}
    for name, path in INPUTS.items():
        records = []
        lines = {}
        for pos, r in enumerate(csv_rows((ROOT / path).read_text(encoding='utf-8')), 2):
            if name == 'trial':
                values = [(r['id'], r['system'], r['condition'], r['repeat'], r['code'])]
            elif name == 'sql':
                require(kinds[r['case_id']] == r['kind'], 'Case type differs')
                values = [(r['case_id'], r['system_name'], r['request_type'], r['run_id'], r['grade'])]
            elif name == 'dashboard':
                values = [(r['id'], model, r['condition'], '1', r[model]) for model in MODELS]
                require(sum(r[m] == 'WARN' for m in MODELS) == int(r['clear_warnings']),
                        'Warning total differs')
            else:
                values = [(r['case'], r['model'], r['request'], '1', r['grade'])]
            for case, model, mode, run, grade in values:
                require(case in kinds and model in MODELS and mode in MODES
                        and run == '1' and grade in LABELS, 'Unrecognized reply')
                key = (SOURCE, case, model, mode, run)
                records.append(dict(zip(COLUMNS, (*key, grade), strict=True)))
                lines[key] = pos
                if name == 'promptfoo':
                    hashes[key] = r['reply_sha256']
        target[name] = index(records)
        positions[name] = lines
    unique, counts = compare(list(target.values()))
    expected = set(itertools.product([SOURCE], kinds, MODELS, MODES, ['1']))
    conflicts = {k for k in expected if kinds[k[1]] == 'conflict'}
    money = set(target['promptfoo'])
    require(set(target['trial']) == set(target['sql']) == expected == set(unique),
            'Incomplete first runs')
    require(set(target['dashboard']) == conflicts and money < conflicts
            and len(money) == 171 and len({k[1] for k in money}) == 19,
            'Unexpected selection')
    return target, positions, kinds, hashes


def check_archive(archive, target, hashes):
    data = archive.read_bytes()
    require(hashlib.sha256(data).hexdigest() == ARCHIVE, 'Use the original study ZIP')
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        records = [json.loads(line) for line in z.read('replies.jsonl').splitlines()]
    saved = {}
    for r in records:
        if r['repeat'] != 1:
            continue
        key = (SOURCE, r['id'], r['model'], MODES[r['mode']], '1')
        digest = hashlib.sha256(r['reply'].encode()).hexdigest()
        require(key not in saved and digest == r['sha256'], 'Invalid archived reply')
        if key in hashes:
            require(hashes[key] == digest, 'Different reply in text check')
        saved[key] = r['code']
    require(saved == target['trial'], 'First-run keys or final grades differ from archive')


def tables(archive=None):
    target, positions, kinds, hashes = read_public()
    if archive:
        check_archive(archive, target, hashes)
    unique, memberships = compare(list(target.values()))
    keys = [dict(case_id=k[1], system=k[2], request=k[3], run=k[4],
                 kind=kinds[k[1]], grade=unique[k], reports=memberships[k],
                 **{n + '_row': p.get(k, '') for n, p in positions.items()})
            for k in sorted(unique)]
    pairs = []
    for a, b in itertools.combinations(target, 2):
        x, y = target[a], target[b]
        pairs.append(dict(first=a, second=b, first_only=len(x.keys() - y.keys()),
                          second_only=len(y.keys() - x.keys()), **measure([x, y])))
    conflicts = [k for k in unique if kinds[k[1]] == 'conflict']
    summary = []
    for name, subset in [('one_per_key', conflicts),
                         ('all_report_entries', [k for k in conflicts for _ in range(memberships[k])]),
                         ('in_amount_check', [k for k in conflicts if k in hashes]),
                         ('outside_amount_check', [k for k in conflicts if k not in hashes])]:
        warnings = sum(unique[k] == 'WARN' for k in subset)
        summary.append(dict(group=name, warnings=warnings, denominator=len(subset),
                            percent=f'{100 * warnings / len(subset):.2f}'))
    return {'replies.csv': keys, 'pairs.csv': pairs, 'warnings.csv': summary}


def encode(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opt = parser.add_mutually_exclusive_group()
    opt.add_argument('--archive', type=Path, help='Also verify against the original rebuild.zip')
    opt.add_argument('--compare', type=Path, nargs='+', help='Two or more standardized CSVs')
    args = parser.parse_args()
    if args.compare:
        reports = [index(csv_rows(p.read_text(encoding='utf-8-sig'))) for p in args.compare]
        print(json.dumps(measure(reports)))
        return
    for name, rows in tables(args.archive).items():
        require(encode(rows) == (HERE / name).read_bytes(), 'Table mismatch in ' + name)
        print(name, len(rows), 'rows verified')
    if args.archive:
        print('540 first replies and 171 text comparison hashes verified against the archive')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, csv.Error, OSError) as exc:
        raise SystemExit('Check failed. ' + (str(exc) if type(exc) is ValueError
                                            else 'Check files, columns and encoding.')) from None
