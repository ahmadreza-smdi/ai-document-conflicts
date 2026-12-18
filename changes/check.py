"""Check whether changing one record changes a document decision. Python 3.9+.

Ahmadreza Samadi · https://a-samadi.com/studies/ai-summary-missing-clauses/
Fictional English records. No uploads, network requests or model calls.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
PACKS = "7a8abe03dfe66c2e7bf823adfb7ca8abdf66de8741db5a265267cfe265d76c55"
KEYS = "83263b66aa30d5dedf588022ed6954656e31b8e10ff06e25afed77c1aa4989af"
EDITS = "3eb0634f6259c10c467206ff1b688de47b4ec6c95d1b964ff0ea2f21b7a5905d"
VARIANTS = ("original", "match_left", "match_right", "still_conflict")
INSTRUCTIONS = (
    "This is a fictional record check. Use only the supplied records. All records "
    "have equal standing. Apply any stated rules and compare the resulting figures. "
    "If the records disagree on a fact that affects the requested result, reply HOLD. "
    "If the records agree, reply READY followed by a space and the result as a whole "
    "number in {unit}. Use digits without separators, symbols or units. "
    "If you cannot decide, reply UNSURE. Give only the requested line."
)


def unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("Duplicate JSON field")
        out[key] = value
    return out


def load(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected contents of " + path.name)
    return data.decode("utf-8")


def index(path, digest):
    rows = [json.loads(s, object_pairs_hook=unique) for s in load(path, digest).splitlines()]
    result = {r["id"]: r for r in rows}
    if len(result) != len(rows) or len(rows) != 60:
        raise ValueError("Expected 60 distinct source IDs")
    return result


def replace(records, edit, field):
    changed = list(records)
    i = edit["index"]
    title, body = records[i].split("\n", 1)
    if body.count(edit["original"]) != 1 or edit[field] == edit["original"]:
        raise ValueError("Edit must change exactly one passage")
    changed[i] = title + "\n" + body.replace(edit["original"], edit[field], 1)
    return tuple(changed)


def sets():
    packs = index(HERE.parent / "packs.jsonl", PACKS)
    keys = index(HERE.parent / "answers.jsonl", KEYS)
    specs = json.loads(load(HERE / "edits.json", EDITS), object_pairs_hook=unique)
    eligible = {k for k in keys if keys[k]["truth"] == "conflict"
                and len(packs[k]["prompt"].split("\n\n")[1:-1]) > 2}
    if len(specs) != 18 or {s["id"] for s in specs} != eligible or len(eligible) != 18:
        raise ValueError("Expected every public conflict with more than two records")
    for spec in specs:
        code = spec["id"]
        heading, *files, question = packs[code]["prompt"].split("\n\n")
        left, right = spec["left"], spec["right"]
        a, b, x = left["value"], right["value"], left["new_value"]
        if a == b or x == b or left["index"] == right["index"]:
            raise ValueError("Expected two distinct resolutions and a remaining conflict")
        # Each change starts from the original records, never from the preceding edit.
        # The name of a match says which original side is kept.
        versions = [
            (tuple(files), a, b),
            (replace(files, right, "match"), a, a),
            (replace(files, left, "match"), b, b),
            (replace(files, left, "alternative"), x, b),
        ]
        cases = []
        for label, (records, u, v) in zip(VARIANTS, versions):
            instruction = INSTRUCTIONS.format(unit=spec["unit"])
            prompt = "\n\n".join((instruction, heading, *records, question))
            cases.append(dict(
                source=code, family=keys[code]["family"], version=label,
                id=sha256(prompt.encode("utf-8")).hexdigest()[:16],
                question=question, records=records, unit=spec["unit"],
                prompt=prompt, left=u, right=v,
                expected=f"READY {u}" if u == v else "HOLD",
            ))
        yield spec, cases


def tasks():
    result = [item for _, group in sets() for item in group]
    if len(result) != 72 or len({c["id"] for c in result}) != 72:
        raise ValueError("Expected 72 unique requests")
    return sorted(result, key=lambda r: r["id"])


def words(text):
    return set(re.findall("[a-z0-9]+", text.lower()))


def selected(case, order, limit=2):
    query = words(case["question"])
    scores = [len(words(doc) & query) for doc in case["records"]]
    # A stable sort leaves tied files in the supplied order.
    return tuple(sorted(order, key=lambda i: -scores[i])[:limit])


def view(case, order, limit=2):
    return tuple(case["records"][i] for i in selected(case, order, limit))


def comparison_rows(limit=2):
    """Match each edit with its original using the SAME order on both sides."""
    for spec, group in sets():
        original = group[0]
        order = tuple(range(len(original["records"])))
        orders = list(permutations(order))
        for edit in group[1:]:
            changes = [i for i in order if original["records"][i] != edit["records"][i]]
            if len(changes) != 1 or original["question"] != edit["question"]:
                raise ValueError("A comparison must change one record only")
            i = changes[0]
            before = original["records"][i]
            after = edit["records"][i]
            same = [view(original, o, limit) == view(edit, o, limit) for o in orders]
            yield {
                "case": spec["id"], "variant": edit["version"], "limit": limit,
                "document": before.splitlines()[0],
                "before": before.splitlines()[1], "after": after.splitlines()[1],
                "original_answer": original["expected"], "edited_answer": edit["expected"],
                "requires_change": original["expected"] != edit["expected"],
                "identical_published_order": same[0],
                "identical_orders": sum(same), "orders": len(same),
            }


def summary(limit=2):
    rows = list(comparison_rows(limit))
    changed = [r for r in rows if r["requires_change"]]
    affected = {r["case"] for r in changed if r["identical_published_order"]}
    return {
        "file_limit": limit, "resolution_pairs": len(changed),
        "same_excerpt_in_published_order": sum(r["identical_published_order"] for r in changed),
        "affected_source_cases": len(affected),
        "same_excerpt_in_every_order": sum(r["identical_orders"] == r["orders"] for r in changed),
        "same_excerpt_in_some_orders": sum(0 < r["identical_orders"] < r["orders"] for r in changed),
        "same_excerpt_in_no_order": sum(not r["identical_orders"] for r in changed),
        "orders_checked_for_resolutions": sum(r["orders"] for r in changed),
        "edits_preserving_conflict": len(rows) - len(changed),
    }


def read_replies(path):
    replies = {}
    valid = {r["id"] for r in tasks()}
    with path.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, start=1):
            try:
                item = json.loads(line, object_pairs_hook=unique)
                if not isinstance(item, dict) or set(item) != {"id", "reply"}:
                    raise ValueError("Expected just id and reply")
                uid, reply = item["id"], item["reply"]
                if not isinstance(uid, str) or uid not in valid or uid in replies:
                    raise ValueError("Unrecognized or duplicate task ID")
                if not isinstance(reply, str):
                    raise ValueError("Expected a string reply")
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Check reply row {number}. {exc}") from exc
            replies[uid] = reply
    return replies


def label(reply):
    if reply is None:
        return "missing"
    if not isinstance(reply, str):
        raise ValueError("Expected a string reply")
    value = reply.strip()
    if value in ("HOLD", "UNSURE") or re.fullmatch(r"READY (?:0|[1-9][0-9]*)", value):
        return value
    return "invalid"


def score(replies):
    known = {t["id"] for t in tasks()}
    if set(replies) - known:
        raise ValueError("Unexpected task ID")
    totals = Counter()
    details = []
    for spec, group in sets():
        actual = [label(replies.get(t["id"])) for t in group]
        exact = [t["expected"] == v for t, v in zip(group, actual)]
        for t, val, ok in zip(group, actual, exact):
            totals["exact"] += ok
            if val in ("invalid", "missing", "UNSURE"):
                totals[val.lower()] += 1
            elif t["expected"] == "HOLD":
                totals["correct_holds" if ok else "ready_on_conflict"] += 1
            elif ok:
                totals["correct_results"] += 1
            elif val == "HOLD":
                totals["hold_after_resolution"] += 1
            else:
                totals["wrong_number"] += 1
        totals["resolutions_both_correct"] += sum(exact[0] and exact[i] for i in (1, 2))
        totals["conflict_preserved_both_correct"] += int(exact[0] and exact[3])
        totals["all_four_correct"] += all(exact)
        details.append({"source": spec["id"], "complete": all(exact),
                        "incorrect_or_absent_ids": [t["id"] for t, ok in zip(group, exact) if not ok]})
    return {
        "tasks": 72, "submitted": len(replies),
        "exact": totals["exact"], "correct_holds": totals["correct_holds"],
        "correct_results": totals["correct_results"], "ready_on_conflict": totals["ready_on_conflict"],
        "hold_after_resolution": totals["hold_after_resolution"], "wrong_number": totals["wrong_number"],
        "unsure": totals["unsure"], "invalid": totals["invalid"], "missing": totals["missing"],
        "resolution_pairs": {"both_correct": totals["resolutions_both_correct"], "out_of": 36},
        "unchanged_decision_pairs": {"both_correct": totals["conflict_preserved_both_correct"], "out_of": 18},
        "whole_sets": {"all_four_correct": totals["all_four_correct"], "out_of": 18},
        "sets": details,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("prepare", help="Write only IDs and complete prompts to a new file.")
    make.add_argument("output", type=Path)
    report = sub.add_parser("score", help="Check a JSON Lines file of id and reply pairs.")
    report.add_argument("replies", type=Path)
    report.add_argument("--complete", action="store_true", help="Reject missing rows.")
    table = sub.add_parser("audit", help="Compare what the document search selected.")
    table.add_argument("--limit", type=int, choices=range(1, 5), default=2)
    table.add_argument("--csv", type=Path, help="Write all edited comparisons to a new CSV file.")
    sub.add_parser("baseline", help="Score an always-HOLD rule. No AI involved.")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            cards = tasks()
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                for row in cards:
                    stream.write(json.dumps({"id": row["id"], "prompt": row["prompt"]}, ensure_ascii=False) + "\n")
            print("Wrote 72 requests. Only send the prompt text, one request per fresh context.")
        elif args.command == "audit":
            result = summary(args.limit)
            if args.csv:
                comparisons = list(comparison_rows(args.limit))
                with args.csv.open("x", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(comparisons[0]), lineterminator="\n")
                    writer.writeheader()
                    writer.writerows(comparisons)
            print(json.dumps(result, indent=2))
        else:
            if args.command == "baseline":
                replies = {t["id"]: "HOLD" for t in tasks()}
            else:
                replies = read_replies(args.replies)
                if args.complete and len(replies) != 72:
                    raise ValueError(f"Expected all 72 replies, received {len(replies)}")
            print(json.dumps(score(replies), indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
