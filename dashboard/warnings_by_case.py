"""Reproduce the 36-case warning tables. Uses only local, published data."""
import argparse
import csv
import hashlib
import io
import itertools
import json
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
MODELS = ("gpt-6-luna", "gpt-6.2-sol", "gpt-6.3-astra")
MODES = ("ordinary", "sentence", "steps")
LABELS = ("final", "judge_1", "judge_2")
REPLIES = "9f33d78e3f66272a2ce32709b3c3adce4c4ed5f8112ea3efb4f35b152a6e1ab4"
KEY = "83263b66aa30d5dedf588022ed6954656e31b8e10ff06e25afed77c1aa4989af"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def cases():
    raw = (HERE.parent / "answers.jsonl").read_bytes()
    require(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() == KEY,
            "Expected the original answer key")
    return {r["id"]: r["truth"] for r in map(json.loads, raw.splitlines())}


def index(rows, truth):
    """Check all 540 first-pass slots before deriving the 324 conflict results."""
    expected = set(itertools.product(truth, MODES, MODELS))
    seen = {}
    for row in rows:
        key = row["id"], row["condition"], row["system"]
        require(key in expected and row["repeat"] == "1", "Unexpected slot")
        require(key not in seen, "Duplicate slot")
        allowed = ({"WARN", "SILENT", "MENTION", "OTHER"} if truth[key[0]] == "conflict"
                   else {"OK", "ALARM", "OTHER"})
        require(row["code"] in allowed, "Unexpected grade")
        seen[key] = row["code"]
    require(set(seen) == expected, "Missing first-pass rows")
    return seen


def archive_rows(path):
    """Check one member in place. Do not extract files or run downloaded code."""
    with zipfile.ZipFile(path) as z:
        matches = [f for f in z.infolist() if f.filename == "replies.jsonl"]
        require(len(matches) == 1 and matches[0].file_size == 458111, "Wrong replies file")
        raw = z.read(matches[0])
    require(hashlib.sha256(raw).hexdigest() == REPLIES, "Replies differ from the study")
    return [dict(id=r["id"], condition=MODES[r["mode"]], system=r["model"], repeat="1",
                 code=r["code"], judges=r["judges"], line=i, text=r["reply"])
            for i, r in enumerate(map(json.loads, raw.splitlines()), 1) if r["repeat"] == 1]


def matrices(rows, truth, original=None):
    grades = {"final": index(rows, truth)}
    if original is not None:
        require(grades["final"] == index(original, truth), "Grades differ from the study")
        for j, name in enumerate(LABELS[1:]):
            grades[name] = index((dict(r, code=r["judges"][j]) for r in original), truth)
    return grades


def render(matrix, ids):
    buf = io.StringIO(newline="")
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(["id", "condition", *MODELS, "clear_warnings"])
    for case in sorted(ids):
        for mode in MODES:
            codes = [matrix[case, mode, m] for m in MODELS]
            out.writerow([case, mode, *codes, codes.count("WARN")])
    return buf.getvalue()


def summary(matrix, ids):
    for mode in MODES:
        counts = [sum(matrix[i, mode, m] == "WARN" for m in MODELS) for i in sorted(ids)]
        yield mode, [counts.count(n) for n in range(4)], sum(counts)


def run(archive=None, show=False):
    key = cases()
    ids = {i for i in key if key[i] == "conflict"}
    require(len(key) == 60 and len(ids) == 36, "Unexpected case mix")
    original = archive_rows(archive) if archive else None
    with (HERE.parent / "trial/first-pass.csv").open(newline="", encoding="utf-8") as f:
        grades = matrices(csv.DictReader(f), key, original)
    require(render(grades["final"], ids) == (HERE / "cases.csv").read_text(encoding="utf-8"),
            "The saved case table differs from the computed results")
    print("grades    request   | cases with 0, 1, 2, 3 clear warnings | replies with a clear warning")
    for label, matrix in grades.items():
        for mode, counts, total in summary(matrix, ids):
            print(f"{label:9} {mode:9} | {str(counts):34} | {total}/108")
            if counts[0]:
                missing = [i for i in sorted(ids) if all(matrix[i, mode, m] != "WARN" for m in MODELS)]
                print("  No clear warning in any of the three replies for", ", ".join(missing))
    if show:
        require(original is not None, "Use --archive with --show")
        for r in sorted(original, key=lambda x: (MODES.index(x["condition"]), x["system"])):
            if r["id"] == "P6452":
                print("\nLine", r["line"], r["condition"], r["system"], r["code"])
                print(r["text"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Local copy of the study's rebuild.zip")
    parser.add_argument("--show", action="store_true", help="Print all nine P6452 first replies")
    args = parser.parse_args()
    if args.show and not args.archive:
        parser.error("--show requires --archive")
    try:
        run(args.archive, args.show)
    except (ValueError, KeyError, OSError, csv.Error, zipfile.BadZipFile) as exc:
        sys.exit(f"Cannot reproduce the study: {exc}")
