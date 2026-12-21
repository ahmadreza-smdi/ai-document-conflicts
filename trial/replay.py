"""Recreate all nine omissions from local data. Never contacts a model."""
import argparse
import csv
from fractions import Fraction
import hashlib
import io
import itertools
from pathlib import Path
import sys
import zipfile

from coverage_check import HERE, KEY, PROMPTS, inspect, read_rows, strict_json

MODELS = {"gpt-6-luna": "luna", "gpt-6.2-sol": "sol", "gpt-6.3-astra": "astra"}
DIGEST = "9f33d78e3f66272a2ce32709b3c3adce4c4ed5f8112ea3efb4f35b152a6e1ab4"


def labels(row):
    return tuple(row[k] for k in (*KEY, "code"))


def original(archive):
    """Use only the published replies member. Never extract the archive."""
    with zipfile.ZipFile(archive) as z:
        members = [m for m in z.infolist() if m.filename == "replies.jsonl"]
        if len(members) != 1 or members[0].file_size != 458111:
            raise ValueError("Expected the published replies file")
        data = z.read(members[0])
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("The published replies checksum differs")
    raw = [strict_json(line) for line in data.splitlines()]
    return [dict(system=r["model"], condition=PROMPTS[r["mode"]],
                 repeat=str(r["repeat"]), id=r["id"], reply=r["reply"], code=r["code"],
                 judges=r["judges"])
            for r in raw if r["repeat"] == 1]


def inputs(archive=None):
    plan = strict_json((HERE / "plan.json").read_text(encoding="utf-8"))
    if plan != dict(systems=list(MODELS), conditions=list(PROMPTS), repeats=["1"], cases="all"):
        raise ValueError("Use the original first-pass plan for this replay")
    with (HERE / "first-pass.csv").open(encoding="utf-8", newline="") as source:
        compact = list(csv.DictReader(source))
    if archive:
        rows = original(archive)
        if sorted(map(labels, compact)) != sorted(map(labels, rows)):
            raise ValueError("The saved labels differ from the study archive")
    else:
        # A label stands in for a received row only. Never infer a grade from text.
        rows = [dict(r, reply="[coded row]") for r in compact]
    truth = {r["id"]: r["truth"] for _, r in read_rows(HERE.parent / "answers.jsonl")}
    if not inspect(plan, enumerate(rows, 1))["complete"]:
        raise ValueError("Incomplete first-pass data")
    for r in rows:
        conflict = truth[r["id"]] == "conflict"
        allowed = ("WARN", "SILENT", "MENTION", "OTHER") if conflict else ("ALARM", "OK", "OTHER")
        if r["code"] not in allowed:
            raise ValueError("Invalid code for case type")
    return plan, rows, truth


def scores(conflicts):
    rates = {}
    for system, short in MODELS.items():
        selected = [r for r in conflicts if r["system"] == system]
        rates[short] = (sum(r["code"] == "WARN" for r in selected), len(selected))
    ratios = {name: Fraction(*pair) for name, pair in rates.items()}
    highest = "+".join(name for name, rate in ratios.items() if rate == max(ratios.values()))
    return rates, highest


def scenarios(plan, rows, truth):
    for system, prompt in [("", "")] + list(itertools.product(MODELS, PROMPTS)):
        saved = [r for r in rows if (r["system"], r["condition"]) != (system, prompt)]
        report = inspect(plan, enumerate(saved, 1))
        conflicts = [r for r in saved if truth[r["id"]] == "conflict"]
        common = [r for r in conflicts if r["condition"] != prompt]
        pooled, high = scores(conflicts)
        matched, comparable = scores(common)
        line = dict(omitted_system=system, omitted_condition=prompt, replies=len(saved),
                    full_groups=sum(not g["missing"] for g in report["groups"]),
                    planned_missing=report["missing"], conflicts=len(conflicts),
                    silent=sum(r["code"] == "SILENT" for r in conflicts))
        for prefix, counts, leader in [("available", pooled, high), ("matched", matched, comparable)]:
            for model, (warn, total) in counts.items():
                line[f"{prefix}_{model}_warn"] = warn
                line[f"{prefix}_{model}_conflicts"] = total
            line[prefix + "_highest"] = leader
        # Restore the planned denominator while leaving missing grades unknown.
        bounds = ("known_warn", "max_possible_warn", "planned_conflicts_for_system",
                  "best_complete_peer_warn", "missing_warn_needed_to_lead")
        line.update(dict.fromkeys(bounds, ""))
        if system:
            name = MODELS[system]
            peers = [pair for other, pair in pooled.items() if other != name]
            known, seen = pooled[name]
            best = max(warn for warn, _ in peers)
            target = peers[0][1]
            line.update(zip(bounds, [known, known + target - seen, target, best, best + 1 - known]))
        yield line


def to_csv(rows):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, help="Verify against a local copy of the study rebuild.zip")
    p.add_argument("--csv", action="store_true", help="Write all raw counts to standard output")
    args = p.parse_args()
    try:
        plan, rows, truth = inputs(args.archive)
        results = list(scenarios(plan, rows, truth))
    except (ValueError, KeyError, TypeError, OSError, csv.Error, zipfile.BadZipFile) as err:
        print("Replay failed. Check the local study files.", type(err).__name__, file=sys.stderr)
        return 2
    if args.csv:
        sys.stdout.write(to_csv(results))
        return 0
    print("Original replies verified." if args.archive else "Saved labels only. No reply text checked.")
    print("Simulated omissions | Missing | Silent/conflicts | Most warnings by share")
    print("                                                   available / matched")
    for r in results:
        name = MODELS.get(r["omitted_system"], "none") + " " + r["omitted_condition"]
        print(f"{name:20} {r['planned_missing']:7} {r['silent']:8}/{r['conflicts']:<9}",
              f"{r['available_highest']:>12} / {r['matched_highest']}")
    print("Matched keeps only prompt styles present for all three systems.")
    possible = sum(r["missing_warn_needed_to_lead"] <= r["max_possible_warn"] - r["known_warn"]
                   for r in results[1:])
    print(f"In {possible} of 9 omissions, the missing grades could change the full comparison.")
    if args.archive:
        print("Before and after omitting Luna ordinary | Highest matched warning share")
        for index, label in enumerate(("First AI judge", "Second AI judge", "Final codes")):
            graded = [dict(r, code=(r["judges"] + [r["code"]])[index]) for r in rows]
            before, after = itertools.islice(scenarios(plan, graded, truth), 2)
            print(f"{label:17} {before['silent']}/324 -> {after['silent']}/288 | {after['matched_highest']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
