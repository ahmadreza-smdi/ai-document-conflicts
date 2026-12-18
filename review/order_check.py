"""Enumerate file orders for the public document exercise. No model or network calls."""
import argparse
from collections import Counter
import hashlib
from itertools import permutations
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
PACKS = "7a8abe03dfe66c2e7bf823adfb7ca8abdf66de8741db5a265267cfe265d76c55"
KEYS = "83263b66aa30d5dedf588022ed6954656e31b8e10ff06e25afed77c1aa4989af"


def load(filename, expected):
    data = (ROOT / filename).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Expected the public version 1.0.0 of " + filename)
    records = [json.loads(line) for line in data.decode("utf-8").splitlines()]
    by_id = {row["id"]: row for row in records}
    if len(by_id) != len(records) or len(records) != 60:
        raise ValueError("Expected 60 unique cases")
    return by_id


def words(text):
    return set(re.findall("[a-z0-9]+", text.lower()))


def select(order, scores):
    # Stable sort preserves arrival order among records with equal scores.
    first = sorted(order, key=lambda title: -scores[title])[:2]
    return tuple(sorted(first))  # Count membership, ignoring order within a pair.


def examine(prompt):
    _, *docs, question = prompt.split("\n\n")
    terms = words(question)
    hits = {doc.splitlines()[0]: sorted(terms & words(doc)) for doc in docs}
    if not 2 <= len(docs) <= 4 or len(hits) != len(docs):
        raise ValueError("Expected two to four distinct record titles")
    scores = {title: len(matches) for title, matches in hits.items()}
    pairs = Counter(select(order, scores) for order in permutations(scores))
    return question, hits, pairs


def study():
    packs = load("packs.jsonl", PACKS)
    keys = load("answers.jsonl", KEYS)
    if packs.keys() != keys.keys():
        raise ValueError("Unmatched answer keys")
    for case, pack in packs.items():
        question, hits, pairs = examine(pack["prompt"])
        cited = {entry["document"] for entry in keys[case]["proof"]}
        if cited != hits.keys():
            raise ValueError("Unexpected set of cited documents for " + case)
        yield case, question, hits, pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", help="Show the matching words and pairs for one case")
    args = parser.parse_args()
    rows = list(study())
    if args.case:
        for case, question, hits, pairs in rows:
            if case == args.case:
                print(case, question)
                for title, matches in hits.items():
                    print(f"  {title} | {len(matches)} | {', '.join(matches) or '(none)'}")
                for (a, b), n in sorted(pairs.items()):
                    print(f"  {n} of {sum(pairs.values())} orders select {a} + {b}")
                return
        parser.error("Choose a public case ID such as P9245 or P3529")
    print("Documents | Cases | Orders | Same pair | Different pairs")
    for count in (2, 3, 4):
        group = [pairs for _, _, hits, pairs in rows if len(hits) == count]
        orders = sum(sum(p.values()) for p in group)
        stable = sum(len(p) == 1 for p in group)
        print(f"{count} | {len(group)} | {orders} | {stable} | {len(group) - stable}")
    print("Cases with different pairs")
    print(" ".join(sorted(case for case, _, _, pairs in rows if len(pairs) > 1)))


if __name__ == "__main__":
    main()
