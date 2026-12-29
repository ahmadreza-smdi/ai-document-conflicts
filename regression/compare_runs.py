"""Compare two retrieval runs on the same questions. Python 3.10+, no dependencies."""
import argparse
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import json
from pathlib import Path
import sys


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read_key(path):
    """BEIR-style positive source labels. Every listed source is required."""
    rows = Path(path).read_text(encoding='utf-8-sig').splitlines()
    need(rows and rows[0] == 'query-id\tcorpus-id\tscore', 'Expected the positive TSV header')
    targets = defaultdict(set)
    for n, line in enumerate(rows[1:], 2):
        fields = line.split('\t')
        need(len(fields) == 3 and fields[2] == '1', f'Expected positive label 1 at row {n}')
        q, doc, _ = fields
        need(all(t and not any(c.isspace() for c in t) for t in (q, doc)), f'Bad IDs at row {n}')
        need(doc not in targets[q], f'Duplicate positive pair at row {n}')
        targets[q].add(doc)
    need(targets, 'No labeled questions')
    return dict(targets)


def read_run(path, targets, missing_as_empty=False):
    """Validate a six-field TREC file. Preserve explicit rank order inside ties."""
    groups = {q: {} for q in targets}
    seen = set()
    tags = set()
    for n, line in enumerate(Path(path).read_text(encoding='utf-8-sig').splitlines(), 1):
        if not line.strip():
            continue
        row = line.split()
        need(len(row) == 6 and row[1] == 'Q0', f'Expected six TREC fields at row {n}')
        q, _, doc, rank, value, tag = row
        need(q in targets, f'Unlabeled query at row {n}')
        need(rank.isascii() and rank.isdecimal() and len(rank) <= 12, f'Bad rank at row {n}')
        slot = int(rank)
        need(slot > 0 and slot not in groups[q], f'Bad or repeated rank at row {n}')
        need((q, doc) not in seen, f'Repeated document at row {n}')
        try:
            score = Decimal(value)
        except InvalidOperation as exc:
            raise ValueError(f'Bad score at row {n}') from exc
        need(score.is_finite(), f'Non-finite score at row {n}')
        tags.add(tag)
        seen.add((q, doc))
        groups[q][slot] = (doc, score)
    need(len(tags) == 1, 'Expected one nonempty run per file')
    out = {}
    for q, slots in groups.items():
        need(slots or missing_as_empty, f'Missing question {q}')
        need(sorted(slots) == list(range(1, len(slots) + 1)), f'Noncontiguous ranks for {q}')
        ranked = [slots[i] for i in sorted(slots)]
        need(all(a[1] >= b[1] for a, b in zip(ranked, ranked[1:])), f'Scores rise for {q}')
        out[q] = ranked
    return out


def view(wanted, ranked, k):
    selected = [d for d, _ in ranked[:k]]
    missing = sorted(wanted.difference(selected))
    matched = len(wanted) - len(missing)
    # A full file can depend on which tied records occupy the last slots.
    possible = certain = not missing
    if len(ranked) > k and ranked[k - 1][1] == ranked[k][1]:
        threshold = ranked[k][1]
        higher = {d for d, s in ranked if s > threshold}
        level = {d for d, s in ranked if s == threshold}
        left = wanted - higher
        possible = left <= level and len(left) <= k - len(higher)
        certain = not left
    return dict(shown=selected, missing=missing, matched=matched, complete=not missing,
                possible=possible, certain=certain)


def compare(targets, before, after, k):
    """Use validated read_key and read_run outputs. Classify every question exactly once."""
    need(type(k) is int and k > 0, 'Use a positive integer cutoff')
    need(targets and targets.keys() == before.keys() == after.keys(), 'Question sets differ')
    rows = []
    for q, wanted in sorted(targets.items()):
        need(wanted, 'No required documents for ' + q)
        a = view(wanted, before[q], k)
        b = view(wanted, after[q], k)
        state = {(True, True): 'both', (False, True): 'gain',
                 (True, False): 'loss', (False, False): 'neither'}[a['complete'], b['complete']]
        rows.append(dict(query=q, required=sorted(wanted), before=a, after=b, state=state,
                         forced_gain=not a['possible'] and b['certain'],
                         forced_loss=a['certain'] and not b['possible']))

    def metrics(side):
        recall = sum(Fraction(r[side]['matched'], len(r['required'])) for r in rows) / len(rows)
        return dict(hits=sum(r[side]['matched'] > 0 for r in rows),
                    mean_recall=float(recall),
                    complete=sum(r[side]['complete'] for r in rows))

    groups = {key: [r['query'] for r in rows if r['state'] == key]
              for key in ('both', 'gain', 'loss', 'neither')}
    for key in ('forced_gain', 'forced_loss'):
        groups[key] = [r['query'] for r in rows if r[key]]
    return dict(k=k, questions=len(rows), before=metrics('before'), after=metrics('after'),
                groups=groups, rows=rows)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('key', help='Positive source IDs in a tab-separated file')
    cli.add_argument('before', help='Reference TREC file')
    cli.add_argument('after', help='Candidate TREC file')
    cli.add_argument('-k', type=int, default=3, help='Number of results to keep per question')
    cli.add_argument('--json', action='store_true', help='Write all results to standard output')
    cli.add_argument('--fail-on-loss', action='store_true', help='Exit 1 if any complete file is lost')
    cli.add_argument('--missing-as-empty', action='store_true',
                     help='Treat missing question IDs as zero results in nonempty runs')
    args = cli.parse_args(argv)
    try:
        labels = read_key(args.key)
        a, b = [read_run(p, labels, args.missing_as_empty) for p in (args.before, args.after)]
        report = compare(labels, a, b, args.k)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    groups = report['groups']
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{report['questions']} questions, first {args.k} results")
        for key in ('before', 'after'):
            m = report[key]
            print(f"{key:6}  hits {m['hits']}  mean recall {m['mean_recall']:.2%}  complete {m['complete']}")
        for key in ('gain', 'loss', 'forced_gain', 'forced_loss'):
            print(key, len(groups[key]), *groups[key])
    return int(args.fail_on_loss and bool(groups['loss']))


if __name__ == '__main__':
    sys.exit(main())
