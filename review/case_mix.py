"""Recount the first replies and change the assumed fraction of conflicts.

Run python3 review/case_mix.py rebuild.zip. The input is Ahmadreza Samadi's
December 2026 public study archive. No files are extracted and no model is run.
"""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
from zipfile import BadZipFile, ZipFile


ARCHIVE = "fec987ff2d7d9b407ed168dccbeae5a7a5690e479ab926a34bf64cdee37208eb"
PROMPTS = ("Ordinary", "One sentence", "Three steps")
MODELS = {"gpt-6-luna", "gpt-6.2-sol", "gpt-6.3-astra"}
LABELS = {"conflict": ("WARN", "MENTION", "SILENT", "OTHER"),
          "control": ("OK", "ALARM", "OTHER")}


def counts(path):
    """Return side-by-side totals, preserving the public/reserved distinction."""
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
        if digest.hexdigest() != ARCHIVE:
            raise ValueError("Expected the unchanged December 2026 study ZIP. See case-mix.md.")
        stream.seek(0)
        with ZipFile(stream) as z:
            answers = [json.loads(line) for line in z.read("answers.jsonl").splitlines() if line]
            replies = [json.loads(line) for line in z.read("replies.jsonl").splitlines() if line]
            reserved = json.loads(z.read("private-totals.json"))["counts"]

    truth = {row["id"]: row["truth"] for row in answers}
    if len(answers) != 60 or Counter(truth.values()) != {"conflict": 36, "clean": 12, "explained": 12}:
        raise ValueError("Unexpected public case set")
    primary = [r for r in replies if r["repeat"] == 1]
    observed = {(r["model"], r["mode"], r["id"]) for r in primary}
    expected = {(m, j, k) for m in MODELS for j in range(3) for k in truth}
    if len(replies) != 720 or len(primary) != 540 or observed != expected:
        raise ValueError("Incomplete or duplicate first replies")

    public = Counter()
    for r in primary:
        group = "conflict" if truth[r["id"]] == "conflict" else "control"
        if r["code"] not in LABELS[group]:
            raise ValueError("Unexpected label")
        public[r["mode"], group, r["code"]] += 1
    extra = Counter()
    for mode in range(3):
        for group, labels in LABELS.items():
            for code in labels:
                extra[mode, group, code] = reserved.get(f"{mode}/{group}/all/{code}", 0)
    for data, n, k in ((public, 108, 72), (extra, 36, 24)):
        for mode in range(3):
            for group, total in (("conflict", n), ("control", k)):
                if sum(data[mode, group, c] for c in LABELS[group]) != total:
                    raise ValueError("Unexpected denominator")
    return {"public": public, "reserved": extra, "all": public + extra}


def rates(data, mode):
    def rate(group, code):
        denominator = sum(data[mode, group, c] for c in LABELS[group])
        return Fraction(data[mode, group, code], denominator)
    return rate("conflict", "WARN"), rate("control", "OK")


def score(pair, share):
    """Equal points for a clear warning on a conflict or an OK on a control."""
    if not 0 <= share <= 1:
        raise ValueError("Use a share between 0 and 1")
    warn, ok = pair
    return share * warn + (1 - share) * ok


def equal_share(a, b):
    """Solve score(a, p) == score(b, p) for a unique p in [0, 1]."""
    slope = (a[0] - a[1]) - (b[0] - b[1])
    if not slope:
        return None
    share = (b[1] - a[1]) / slope
    return share if 0 <= share <= 1 else None


def percent(q):
    # Round nonnegative fractions to the nearest 0.01 percentage point, half up.
    units = (q * 10000 + Fraction(1, 2)) // 1
    return f"{units // 100}.{units % 100:02d}%"


def parse_share(s):
    try:
        if len(s) > 24 or any(c not in "0123456789./" for c in s):
            raise ValueError
        q = Fraction(s)
        if 0 <= q <= 1:
            return q
    except (ValueError, ZeroDivisionError):
        pass
    raise argparse.ArgumentTypeError("Give a fraction from 0 to 1, for example 1/20 or 0.05")


def report(data, shares):
    print("Ahmadreza Samadi | December 2026 | Fictional cases, AI labels, first replies only")
    print("One point for WARN on a conflict or OK on a control. No money or time measured.")
    for name in ("public", "reserved", "all"):
        part = data[name]
        print(f"\n{name.upper()}  (reserved cases have public totals only)")
        print(f"{'Request':16} {'WARN/conflict':>15} {'OK/control':>12}")
        pairs = [rates(part, mode) for mode in range(3)]
        for mode, label in enumerate(PROMPTS):
            fractions = []
            for group, code in (("conflict", "WARN"), ("control", "OK")):
                n = sum(part[mode, group, c] for c in LABELS[group])
                fractions.append(f"{part[mode, group, code]}/{n}")
            print(f"{label:16} {fractions[0]:>15} {fractions[1]:>12}")
        print("Conflict share".ljust(18) + "".join(f"{p:>15}" for p in PROMPTS))
        for share in shares:
            values = [percent(score(pair, share)) for pair in pairs]
            print(f"{str(share):18}" + "".join(f"{v:>15}" for v in values))
        equality = equal_share(pairs[0], pairs[2])
        if equality is not None:
            print(f"Ordinary and three steps tie at {equality} ({percent(equality)}).")
    print("\nOnly 3/5 is the designed case mix. Other shares are arithmetic scenarios.")
    print("A tie is sensitive to single labels. Do not use it as a deployment rule.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--share", action="append", type=parse_share,
                        help="Assumed conflict share, e.g. 1/50 or 0.02. May be repeated.")
    args = parser.parse_args()
    try:
        data = counts(args.archive)
    except (OSError, ValueError, BadZipFile) as exc:
        sys.exit(f"Cannot recount this file. {exc}")
    report(data, args.share or [Fraction(1, 100), Fraction(1, 37), Fraction(1, 20), Fraction(3, 5)])


if __name__ == "__main__":
    main()
