"""Compare saved replies with a trial plan. Python 3.9+, local files only."""
import argparse
from collections import Counter
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROMPTS = ("ordinary", "sentence", "steps")
KEY = ("system", "condition", "repeat", "id")
PLAN = ("systems", "conditions", "repeats", "cases")


def fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON field")
    return obj


def strict_json(line):
    def invalid(_):
        raise ValueError("Invalid number")
    return json.loads(line, object_pairs_hook=fields, parse_constant=invalid)


def read_rows(path):
    with path.open(encoding="utf-8-sig") as source:
        for line_no, line in enumerate(source, 1):
            if line.strip():
                try:
                    row = strict_json(line)
                except ValueError:
                    raise ValueError(f"Invalid JSON or duplicate field on line {line_no}") from None
                yield line_no, row


def token(x):
    if not isinstance(x, str) or x != x.strip():
        return False
    # Allow the zero-width non-joiner used in Persian words.
    visible = x.replace(chr(8204), "")
    return visible.isprintable() and bool(visible.strip())


def case_ids():
    cases = [r["id"] for _, r in read_rows(HERE.parent / "packs.jsonl")]
    if len(set(cases)) != 60 or len(cases) != 60:
        raise ValueError("Expected the 60 distinct public cases")
    return cases


def validate(plan):
    if not isinstance(plan, dict) or set(plan) != set(PLAN):
        raise ValueError("Plan needs exactly systems, conditions, repeats and cases")
    public = case_ids()
    dimensions = []
    for name in PLAN:
        values = plan[name]
        if name == "cases" and values == "all":
            values = public
        if not isinstance(values, list) or not values or not all(map(token, values)):
            raise ValueError(f"Use a nonempty list of trimmed labels for {name}")
        if len(set(values)) != len(values):
            raise ValueError(f"Duplicate label in {name}")
        dimensions.append(values)
    if set(dimensions[1]) - set(PROMPTS):
        raise ValueError("Unknown condition in plan")
    if set(dimensions[3]) - set(public):
        raise ValueError("Unknown case in plan")
    return dimensions


def inspect(plan, rows):
    """Count each planned slot once. Diagnostics never contain saved reply text."""
    dimensions = validate(plan)
    allowed = tuple(map(set, dimensions))
    present = set()
    errors = []
    nrows = 0
    for line, row in rows:
        nrows += 1
        if not isinstance(row, dict) or not all(token(row.get(k)) for k in KEY):
            errors.append(dict(line=line, issue="invalid labels"))
            continue
        key = tuple(row[k] for k in KEY)
        outside = [name for name, label, labels in zip(KEY, key, allowed)
                   if label not in labels]
        if outside:
            errors.append(dict(line=line, issue="unplanned", fields=outside))
            continue
        if not isinstance(row.get("reply"), str) or not row["reply"].strip():
            errors.append(dict(line=line, issue="empty reply"))
            continue
        if key in present:
            errors.append(dict(line=line, issue="duplicate"))
            continue
        present.add(key)
    groups = []
    size = len(dimensions[3])
    for key in itertools.product(*dimensions[:3]):
        missing = [i for i in dimensions[3] if key + (i,) not in present]
        groups.append(dict(zip(KEY[:3], key), expected=size, received=size-len(missing),
                           missing=missing))
    total = size * len(groups)
    return dict(complete=not errors and len(present) == total, expected=total,
                rows=nrows, received=len(present), missing=total-len(present),
                groups=groups, errors=errors)


def display(result):
    print("COMPLETE" if result["complete"] else "INCOMPLETE",
          f" {result['received']}/{result['expected']} planned replies")
    for g in result["groups"]:
        if not g["missing"]:
            continue
        label = " | ".join(g[k] for k in KEY[:3])
        which = "entire group missing" if not g["received"] else "missing " + ", ".join(g["missing"])
        print(f"  {label}   {g['received']}/{g['expected']}   {which}")
    for issue, count in sorted(Counter(x["issue"] for x in result["errors"]).items()):
        print(f"  {issue} rows: {count}")
    if result["errors"]:
        print("Use --json for line numbers.")
    print("Coverage only. Check the answers and grading separately.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("replies", type=Path)
    parser.add_argument("--json", action="store_true", help="Report missing IDs and issue line numbers")
    args = parser.parse_args()
    try:
        plan = strict_json(args.plan.read_text(encoding="utf-8-sig"))
        result = inspect(plan, read_rows(args.replies))
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as err:
        if isinstance(err, (UnicodeError, OSError, TypeError, KeyError, RecursionError)):
            err = "Could not read input. Check the paths, case bank and UTF-8 encoding."
        print("Input error:", err, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2))
    else:
        display(result)
    return 0 if result["complete"] else 1


if __name__ == "__main__":
    sys.exit(main())
