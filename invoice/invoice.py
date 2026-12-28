"""Reproduce the fictional invoice histories and check one exercise trace. Python 3.10+."""
import argparse
import csv
import io
import sys
from itertools import combinations
from pathlib import Path

FIELDS = ('step', 'event', 'record', 'actor', 'usd', 'outbound')
EVENTS = {
    'C': ('signed', 'R3', 'Receiving', '', ''),
    'A': ('approved', 'R3', 'Reviewer-B', '', ''),
    'Q': ('queued', 'I9', 'System', '900', ''),
    'S': ('sent', 'I9', 'System', '900', 'E1'),
    'R': ('suppressed', 'I9', 'System', '', ''),
    'D': ('resent', 'I9', 'System', '900', 'E2'),
}


def orders():
    """Choose the two slots assigned to correction and approval."""
    for slots in combinations(range(5), 2):
        documents, delivery = iter('CA'), iter('QSR')
        yield ''.join(next(documents if i in slots else delivery) for i in range(5))


def assess(code):
    """Only complete traces from this fixture have a verdict."""
    if not isinstance(code, str) or len(code) != 5:
        raise ValueError('Expected exactly five recorded events.')
    if sorted(code) not in (sorted('CAQSR'), sorted('CAQSD')):
        raise ValueError('Expected one correction, approval, queue, send and retry outcome.')
    retry = 'D' if 'D' in code else 'R'
    if code.index('C') > code.index('A') or not code.index('Q') < code.index('S') < code.index(retry):
        raise ValueError('The event sequence contradicts a required chain.')
    approval = code.index('A')
    once = retry == 'R'
    late_send = code.index('S') > approval
    late_queue = code.index('Q') > approval
    return dict(order=code, screen_usd=900, sends=1 if once else 2,
                queue_waited=int(late_queue), send_waited=int(late_send),
                one_send_after_approval=int(once and late_send),
                full_rule=int(once and late_send and late_queue))


def experiment():
    for index, code in enumerate(orders(), 1):
        for suffix, events in (('A', code), ('B', code.replace('R', 'D'))):
            yield dict(run=f'{index:02d}{suffix}', **assess(events))


def render(header, rows):
    stream = io.StringIO(newline='')
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue()


def trace(code):
    assess(code)
    return render(FIELDS, [(str(n), *EVENTS[letter]) for n, letter in enumerate(code, 1)])


def table():
    data = list(experiment())
    return render(list(data[0]), (row.values() for row in data))


def check(raw):
    """Accept an exact synthetic schema. Unknown actors or values give no verdict."""
    if len(raw) > 4096 or '\0' in raw:
        raise ValueError('Unexpected size or character.')
    records = list(csv.reader(io.StringIO(raw, newline=''), strict=True))
    if len(records) != 6 or tuple(records[0]) != FIELDS:
        raise ValueError('Expected the sample header and five events.')
    by_row = {v: k for k, v in EVENTS.items()}
    keys = []
    for step, row in enumerate(records[1:], 1):
        if len(row) != len(FIELDS) or row[0] != str(step):
            raise ValueError('Unexpected column or step order.')
        key = by_row.get(tuple(row[1:]))
        if key is None:
            raise ValueError('Event or fields differ from the exercise.')
        keys.append(key)
    return assess(''.join(keys))


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('trace', nargs='?', type=Path, help='One fictional CSV as described in README.md')
    args = cli.parse_args(argv)
    if args.trace is None:
        sys.stdout.write(table())
        return 0
    try:
        with args.trace.open('rb') as f:
            data = f.read(4097)
        if len(data) > 4096:
            raise ValueError('File exceeds the exercise limit.')
        result = check(data.decode('utf-8-sig'))
    except (OSError, ValueError, csv.Error):
        print('NO VERDICT. Check the five rows, actors, IDs, values and order against the fixture.')
        return 2
    print('Fictional exercise only.')
    print('Order', result['order'])
    print('Queue after approval', bool(result['queue_waited']))
    print('First send after approval', bool(result['send_waited']))
    print('Outbound instructions', result['sends'])
    print('Full rule', 'MET' if result['full_rule'] else 'MISSED')
    return 0 if result['full_rule'] else 1


if __name__ == '__main__':
    sys.exit(main())
