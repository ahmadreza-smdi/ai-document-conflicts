"""Reproduce the example TF-IDF ranking offline with the Python standard library."""
from collections import Counter
import json
import math
from pathlib import Path
import re
import sys


def rank(corpus, queries):
    def counts(text):
        return Counter(re.findall('[a-z0-9]+', text.lower()))

    docs = {d: counts(body) for d, body in corpus.items()}
    freq = Counter(term for terms in docs.values() for term in terms)
    weights = {t: 1 + math.log((len(docs) + 1) / (df + 1)) for t, df in freq.items()}

    def unit(terms):
        raw = {t: n * weights[t] for t, n in terms.items() if t in weights}
        norm = math.sqrt(math.fsum(x * x for x in raw.values()))
        return {t: x / norm for t, x in raw.items()}

    vectors = {d: unit(c) for d, c in docs.items()}
    for q, question in sorted(queries.items()):
        v = unit(counts(question))
        scores = {d: round(math.fsum(w * vec.get(t, 0) for t, w in v.items()), 12)
                  for d, vec in vectors.items()}
        order = sorted((d for d in scores if scores[d] > 0), key=lambda d: (-scores[d], d))
        for i, d in enumerate(order, 1):
            yield f'{q} Q0 {d} {i} {scores[d]:.12f} tfidf\n'


def reproduce(folder):
    def load(name):
        return [json.loads(line) for line in (folder / name).read_bytes().splitlines()]

    docs = {r['_id']: r['title'] + ' ' + r['text'] for r in load('corpus.jsonl')}
    queries = {r['_id']: r['text'] for r in load('queries.jsonl')}
    return ''.join(rank(docs, queries)).encode('utf-8')


if __name__ == '__main__':
    sys.stdout.buffer.write(reproduce(Path(__file__).resolve().parent))
