"""Recount initial agreement and later label changes in the public reply archive.

Run python3 review/audit.py /path/to/rebuild.zip. No network or extraction.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from zipfile import BadZipFile, ZipFile

FINGERPRINT = "9f33d78e3f66272a2ce32709b3c3adce4c4ed5f8112ea3efb4f35b152a6e1ab4"


def public_replies(path):
    with ZipFile(path) as archive:
        if archive.namelist().count("replies.jsonl") != 1:
            raise ValueError("Expected one public replies.jsonl file")
        if archive.getinfo("replies.jsonl").file_size > 8_000_000:
            raise ValueError("Unexpected file size")
        data = archive.read("replies.jsonl")
    if hashlib.sha256(data).hexdigest() != FINGERPRINT:
        raise ValueError("Different reply archive. Check the December 2026 version before comparing.")
    rows = [json.loads(line) for line in data.splitlines() if line.strip()]
    labels = {(r["model"], r["mode"], r["repeat"], r["id"]) for r in rows}
    if len(rows) != len(labels) or len({r["id"] for r in rows}) != 60:
        raise ValueError("Case coverage or unique reply check failed")
    return rows


def summarize(rows):
    matches = [r for r in rows if r["judges"][0] == r["judges"][1]]
    revised = [r for r in matches if r["code"] != r["judges"][0]]
    changes = Counter((r["judges"][0], r["code"]) for r in revised)
    return len(rows), len(matches), len(rows) - len(matches), len(revised), changes


def report(path):
    rows = public_replies(path)
    print("Public replies only. The judges and subsequent review used AI.")
    print("No independent human reference labels. Repeats reuse cases.")
    print("Slice              Replies   Agreed   Differed   Agreed then changed")
    for name, group in [
        ("First pass", [r for r in rows if r["repeat"] == 1]),
        ("Additional runs", [r for r in rows if r["repeat"] != 1]),
        ("All public", rows),
    ]:
        n, agree, differ, changed, transitions = summarize(group)
        print(f"{name:18} {n:7}  {agree:7}   {differ:8}   {changed:19}")
    print("\nShared initial label -> final label, all public replies")
    for (before, after), count in sorted(transitions.items()):
        print(f"{before} -> {after}: {count}")
    print("\nChanged agreements, ordered by case ID")
    for r in sorted(rows, key=lambda x: x["id"]):
        x, y = r["judges"]
        if x == y and x != r["code"]:
            print(r["id"], r["model"], "mode", r["mode"], "repeat", r["repeat"],
                  x, "->", r["code"], "|", r["audit"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    try:
        report(cli.parse_args().archive)
    except (OSError, ValueError, BadZipFile) as exc:
        raise SystemExit(str(exc))
