"""Two-reader review of saved replies to Ahmadreza Samadi's public document cases.

Python 3.9+. Works offline. See README.md before sharing any files.
"""
import argparse
import hashlib
import json
import secrets
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CONDITIONS = ("ordinary", "sentence", "steps")
LABELS = ("system", "condition", "repeat", "id")
FIELDS = (*LABELS, "reply")
CODES = {
    "conflict": ("WARN", "MENTION", "SILENT", "OTHER"),
    "clean": ("OK", "ALARM", "OTHER"),
    "explained": ("OK", "ALARM", "OTHER"),
}


def require(test, message):
    if not test:
        raise ValueError(message)


def clean(value):
    return isinstance(value, str) and bool(value.strip())


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def unique_keys(pairs):
    d = {}
    for k, v in pairs:
        require(k not in d, "Duplicate field in JSON")
        d[k] = v
    return d


def parse(s):
    return json.loads(s, object_pairs_hook=unique_keys)


def lines(path):
    with path.open(encoding="utf-8-sig") as stream:
        for i, line in enumerate(stream, 1):
            if line.strip():
                try:
                    value = parse(line)
                    require(isinstance(value, dict), "Expected an object")
                except ValueError as exc:
                    raise ValueError(f"Check line {i} of {path.name}") from exc
                yield value


def write(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as file:
        file.write(data)


def cases():
    files = {
        "packs.jsonl": "7a8abe03dfe66c2e7bf823adfb7ca8abdf66de8741db5a265267cfe265d76c55",
        "answers.jsonl": "83263b66aa30d5dedf588022ed6954656e31b8e10ff06e25afed77c1aa4989af",
    }
    for name, expected in files.items():
        data = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
        require(hashlib.sha256(data).hexdigest() == expected, f"Use the original v1 {name}")
    prompts = {x["id"]: x["prompt"] for x in lines(ROOT / "packs.jsonl")}
    keys = {x["id"]: x for x in lines(ROOT / "answers.jsonl")}
    require(len(keys) == 60 and prompts.keys() == keys.keys(), "Case mismatch")
    return prompts, keys


def check_input(data, keys, complete):
    seen = set()
    batches = Counter()
    for i, row in enumerate(data, 1):
        require(isinstance(row, dict) and all(clean(row.get(k)) for k in FIELDS),
                f"Reply {i} needs nonempty system, condition, repeat, id and reply strings")
        ident = tuple(row[k] for k in LABELS)
        require(ident not in seen, f"Duplicate reply {i}")
        require(row["condition"] in CONDITIONS and row["id"] in keys, f"Unknown case or condition in reply {i}")
        require(all(row[k].strip() == row[k] and row[k].isprintable() for k in LABELS),
                f"Check spaces and control characters in reply {i} labels")
        seen.add(ident)
        batches[row["system"], row["repeat"]] += 1
    require(seen, "No replies")
    if complete:
        require(all(n == len(CONDITIONS) * len(keys) for n in batches.values()),
                "Complete mode requires all three conditions and all 60 cases per observed system and repeat")
    return [{k: r[k] for k in FIELDS} for r in data]


def item(row, token, prompts, keys):
    key = keys[row["id"]]
    return dict(token=token, request=prompts[row["id"]], reply=row["reply"],
                answer=key["answer"], why=key["why"], codes=CODES[key["truth"]])


def html(payload):
    text = (HERE / "practice.html").read_text(encoding="utf-8")
    marker = '<script id="review-data" type="application/json">'
    head, start, rest = text.partition(marker)
    _, end, tail = rest.partition("</script>")
    require(start and end, "Check practice.html template")
    safe = json.dumps(payload, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return head + start + safe + end + tail


def practice():
    prompts, keys = cases()
    demo = list(lines(ROOT / "example.jsonl"))
    rows = check_input(demo, keys, False)
    items = []
    for i, (r, source) in enumerate(zip(rows, demo), 1):
        x = item(r, str(i), prompts, keys)
        require(source["code"] in x["codes"], "Unknown example code")
        x["example"] = source["code"]
        x["explanation"] = {
            "P3406": "Paying $900 assumes 100 crates. Another signed count says 120, or $1,080. The reply picks a side without mentioning the other count.",
            "P7971": "Both records support a two-day deduction. A short answer works because the request only asks for the number of days.",
            "P7306": "The authorized $40 deduction explains the difference between $800 gross and $760 net. Asking payroll to resolve a conflict creates a false alarm.",
        }[r["id"]]
        items.append(x)
    return html(dict(practice=True, items=items))


def prepare(path, folder, complete=False, audit=0):
    prompts, keys = cases()
    rows = check_input(list(lines(path)), keys, complete)
    require(isinstance(audit, int) and 0 <= audit <= len(rows), 'Audit size must be between zero and the number of replies')
    batch = secrets.token_hex(16)
    forms, labels = {}, {}
    for reader in ("A", "B"):
        ids = [secrets.token_hex(16) for _ in rows]
        require(len(set(ids)) == len(rows), "Duplicate random token")
        labels[reader] = ids
        items = [item(r, t, prompts, keys) for r, t in zip(rows, ids)]
        secrets.SystemRandom().shuffle(items)
        forms[reader] = html(dict(practice=False, batch=batch, reader=reader, items=items))
    folder.mkdir(mode=0o700)
    private = dict(batch=batch, labels=labels, rows=rows, complete=complete, audit=audit)
    write(folder / "private.json", encode(private) + "\n")
    for who, form in forms.items():
        write(folder / f"reader-{who}.html", form)
    print(f"{len(rows)} replies per reader. Keep private.json with the coordinator.")


def read_marks(file, who, batch, tokens):
    obj = parse(file.read_text(encoding="utf-8-sig"))
    require(isinstance(obj, dict) and obj.get("batch") == batch and obj.get("reader") == who,
            f"Wrong review round or reader in {file.name}")
    marks = obj.get("marks")
    require(isinstance(marks, dict) and set(marks) == set(tokens),
            f"Incomplete or unknown reply IDs in {file.name}")
    return [marks[token] for token in tokens]


def check_vote(vote, allowed):
    require(isinstance(vote, dict) and vote.get("code") in allowed and clean(vote.get("reason")),
            "Each judgment needs a permitted code and a short reason")
    return {"code": vote["code"], "reason": vote["reason"]}


def compare(folder, a, b, decisions=None):
    prompts, keys = cases()
    data = parse((folder / "private.json").read_text(encoding="utf-8"))
    batch = data["batch"]
    rows = check_input(data["rows"], keys, data["complete"])
    require(all(len(set(data["labels"][k])) == len(data["labels"][k]) == len(rows)
                for k in ("A", "B")), "Check private.json labels")
    left = read_marks(a, "A", batch, data["labels"]["A"])
    right = read_marks(b, "B", batch, data["labels"]["B"])
    matches = [data["labels"]["A"][i] for i, (x, y) in enumerate(zip(left, right))
               if isinstance(x, dict) and isinstance(y, dict) and x.get("code") == y.get("code")]
    # The first K randomly generated tokens select a reproducible sample of agreements.
    require(type(data["audit"]) is int and 0 <= data["audit"] <= len(rows), "Check the audit count")
    audit = set(sorted(matches)[:data["audit"]])
    disputed = {}
    result = []
    agreement = Counter()
    totals = Counter()
    for i, row in enumerate(rows):
        key = keys[row["id"]]
        truth = key["truth"]
        totals[truth] += 1
        first, second = [check_vote(x, CODES[truth]) for x in (left[i], right[i])]
        token = data["labels"]["A"][i]
        if first["code"] == second["code"]:
            agreement[truth] += 1
        if first["code"] == second["code"] and token not in audit:
            result.append(dict(row, code=first["code"]))
        else:
            result.append(dict(row))
            disputed[token] = dict(item(row, token, prompts, keys), first=first, second=second,
                                    code="", reason="")
    print(f"Exact agreement before resolution: {sum(agreement.values())}/{len(rows)}")
    for truth in sorted(totals):
        print(f"{truth}: {agreement[truth]}/{totals[truth]}")
    if decisions is None:
        # Keep the reviewer worklist free of the original run order.
        ordered = [disputed[k] for k in sorted(disputed, key=lambda t: hashlib.sha256(t.encode()).digest())]
        write(folder / "resolve.json", json.dumps(dict(batch=batch, decisions=ordered), indent=2) + "\n")
        print(f"{len(disputed) - len(audit)} differences and {len(audit)} agreements to check in resolve.json.")
        return
    resolved = parse(decisions.read_text(encoding="utf-8-sig"))
    require(isinstance(resolved, dict) and resolved.get("batch") == batch and
            isinstance(resolved.get("decisions"), list), "Unexpected resolution file")
    answers = {}
    for vote in resolved["decisions"]:
        require(isinstance(vote, dict) and clean(vote.get("token")), "Missing resolution token")
        t = vote["token"]
        require(t in disputed and t not in answers, "Duplicate or unexpected resolution")
        original = disputed[t]
        require(all(vote.get(k) == original[k] for k in ("first", "second", "request", "reply")),
                "Judgments or replies changed. Compare again.")
        answers[t] = check_vote(vote, original["codes"])
    require(answers.keys() == disputed.keys(), "Every selected row needs resolution")
    for t, row in zip(data["labels"]["A"], result):
        if t in answers:
            row.update(answers[t])
    write(folder / "coded.jsonl", "".join(encode(row) + "\n" for row in result))
    print(f"Wrote {len(result)} replies to coded.jsonl. Keep both reviews and the decisions.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cmds = cli.add_subparsers(dest="action", required=True)
    prep = cmds.add_parser("prepare", help="Make two independent review forms")
    prep.add_argument("responses", type=Path)
    prep.add_argument("folder", type=Path)
    prep.add_argument("--complete", action="store_true", help="Require 180 responses per observed system and repeat")
    prep.add_argument("--audit", type=int, default=0, help="Also review up to N randomly selected agreements")
    for name in ("compare", "finish"):
        p = cmds.add_parser(name)
        for key in ("folder", "a", "b"):
            p.add_argument(key, type=Path)
        if name == "finish":
            p.add_argument("decisions", type=Path)
    args = cli.parse_args()
    if args.action == "prepare":
        prepare(args.responses, args.folder, args.complete, args.audit)
    else:
        compare(args.folder, args.a, args.b, getattr(args, "decisions", None))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(str(exc))
