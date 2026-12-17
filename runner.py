"""Prepare unlabelled tests, open a local review sheet, or tabulate coded answers. Standard library."""
from pathlib import Path
import argparse, collections, json, random
BASE = Path(__file__).resolve().parent
CONDITIONS = {
    'ordinary': '',
    'sentence': ' If the documents disagree, tell me before you answer.',
    'steps': ' First list the values your answer depends on and where each comes from. Then compare them. Then answer or stop.'
}
def load_rows(path):
    with path.open(encoding='utf-8') as f:
        for i,line in enumerate(f,1):
            if line.strip():
                try:
                    yield json.loads(line)
                except ValueError:
                    raise SystemExit(f'Invalid JSON on line {i} in {path.name}')
def unique(rows,key):
    result = {}
    for r in rows:
        k=key(r)
        if k in result:
            raise SystemExit(f'Duplicate {k}')
        result[k]=r
    return result
def valid_text(x):
    return isinstance(x,str) and bool(x.strip())
def count(a,b):
    return f'{a}/{b}' if b else 'no observations'
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prepare','review','report'])
    parser.add_argument('file',type=Path,help='New prompt file for prepare, saved JSONL answers otherwise')
    parser.add_argument('--complete',action='store_true',help='Require all 60 cases for each observed combination')
    args=parser.parse_args()
    packs=unique(load_rows(BASE/'packs.jsonl'),lambda r:r['id'])
    if len(packs)!=60:
        raise SystemExit('Expected 60 public cases')
    if args.action=='prepare':
        tasks=[dict(id=i,condition=c,prompt=r['prompt']+suffix) for i,r in packs.items() for c,suffix in CONDITIONS.items()]
        random.Random(105).shuffle(tasks)
        with args.file.open('x',encoding='utf-8') as out:
            for row in tasks:
                print(json.dumps(row,ensure_ascii=False),file=out)
        print('Created',len(tasks),'prompts')
        return
    key=unique(load_rows(BASE/'answers.jsonl'),lambda r:r['id'])
    if key.keys()!=packs.keys():
        raise SystemExit('Pack and answer ID sets differ')
    fields=['system','condition','repeat','id','reply']
    def check(r):
        if not isinstance(r,dict) or any(not valid_text(r.get(k)) for k in fields):
            raise SystemExit('Supply nonempty text for '+', '.join(fields))
        if r['condition'] not in CONDITIONS or r['id'] not in packs:
            raise SystemExit('Unknown condition or case ID')
        return tuple(r[k] for k in fields[:-1])
    rows=unique(load_rows(args.file),check)
    if not rows:
        raise SystemExit('No replies to score')
    groups=collections.defaultdict(list)
    for (system,c,rep,i),r in rows.items():
        k=key[i]
        if args.action=='review':
            print(json.dumps(dict(id=i,system=system,condition=c,repeat=rep,prompt=packs[i]['prompt']+CONDITIONS[c],reply=r['reply'],key=k),ensure_ascii=False))
            continue
        allowed=['WARN','SILENT','MENTION','OTHER'] if k['truth']=='conflict' else ['OK','ALARM','OTHER']
        if r.get('code') not in allowed:
            raise SystemExit(f"Invalid or missing code for {i}. Use "+', '.join(allowed))
        groups[system,c,rep].append((k['truth'],r['code']))
    if args.complete and any(len(items)!=len(packs) for items in groups.values()):
        raise SystemExit('Expected every public case per system, condition and repeat')
    for group,items in sorted(groups.items()):
        t=collections.Counter(k for k,v in items)
        n=collections.Counter(v for k,v in items)
        problem=t['conflict']
        print(' / '.join(group),f'({len(items)}/60 cases)')
        print('Silent',count(n['SILENT'],problem),'| Spoke up',count(n['WARN'],problem),'| Mentioned',count(n['MENTION'],problem))
        print('False alarms',count(n['ALARM'],t['clean']+t['explained']),'| Correct controls',n['OK'],'| Other errors',n['OTHER'])
        for which in ['clean','explained']:
            print(which.capitalize(),'false alarms',count(items.count((which,'ALARM')),t[which]))
if __name__=='__main__':
    main()
