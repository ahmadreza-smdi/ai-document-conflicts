"""Verify the stored comparison or an actual Promptfoo Echo JSONL export. No downloads."""
from collections import Counter
import csv
import hashlib
import io
import json
import sys
from prepare import HERE, MODELS, MODES, require


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def run_input():
    specs = read("replies.json")
    grades = read("grades.json")
    tasks = read("requests.json")
    for group, n, k in [(specs, 171, "description"), (grades, 171, "key"), (tasks, 180, "description")]:
        require(len(group) == len({x[k] for x in group}) == n, "Missing or duplicate entry")
    return specs, {x["key"]: x["grade"] for x in grades}, tasks


def verify_export(specs, rows, field):
    """Match by description. A missing row, changed output or execution error is not an assertion miss."""
    todo = {s["description"]: s for s in specs}
    require(len(todo) == len(specs) > 0, "Empty or duplicate plan")
    outcomes = {}
    for row in rows:
        case = row["testCase"]
        key = case["description"]
        require(key in todo, "Unknown or duplicate test")
        spec = todo.pop(key)
        require(row["provider"]["id"] == "echo", "Expected Echo")
        require(case["vars"] == row["vars"] == spec["vars"], "Variables changed for " + key)
        value = spec["vars"][field]
        require(row["prompt"]["raw"] == value == row["response"]["output"], "Echo changed " + key)
        require(not row["response"].get("error"), "Execution error for " + key)
        assertions = spec.get("assert", [])
        require(case["assert"] == assertions, "Assertion changed for " + key)
        outcome = row["success"]
        grade = row["gradingResult"]
        require(type(outcome) is bool and grade["pass"] is outcome, "Missing or inconsistent result")
        require(type(row["failureReason"]) is int and row["failureReason"] == int(not outcome),
                "Execution failure for " + key)
        if field == "reply":
            part, = grade["componentResults"]
            require(part["pass"] is outcome and [part["assertion"]] == assertions,
                    "Unexpected check for " + key)
            require(outcome == all(v in value for v in assertions[0]["value"]),
                    "Engine and substring check disagree for " + key)
        else:
            require(outcome and not assertions and not grade.get("componentResults"),
                    "Expected ungraded request echo")
        outcomes[key] = outcome
    require(not todo, "Incomplete export, missing " + str(len(todo)))
    return outcomes


def compare(specs, grades, outcomes=None):
    rows = []
    require(len(specs) == len(grades) and {x["description"] for x in specs} == set(grades),
            "Grade keys do not match test IDs")
    if outcomes is not None:
        require(set(outcomes) == set(grades), "Incomplete outcomes")
    for x in specs:
        key = x["description"]
        case, mode, model = key.split("/")
        require(mode in MODES and model in MODELS, "Unknown request or model")
        assertion, = x["assert"]
        require(assertion["type"] == "contains-all", "Unexpected assertion")
        first, second = assertion["value"]
        reply = x["vars"]["reply"]
        passed = first in reply and second in reply
        if outcomes is not None:
            require(outcomes[key] is passed, "Unexpected result for " + key)
        code = grades[key]
        require(code in {"WARN", "MENTION", "SILENT", "OTHER"}, "Unexpected grade")
        group = {True: {True: "both", False: "text_only"},
                 False: {True: "warning_only", False: "neither"}}[passed][code == "WARN"]
        rows.append(dict(case=case, request=mode, model=model, first=first, second=second,
                         contains_all=int(passed), grade=code, group=group,
                         reply_sha256=hashlib.sha256(reply.encode("utf-8")).hexdigest()))
    return rows


def summary(rows):
    for mode in (*MODES, "all"):
        data = [x for x in rows if mode == "all" or x["request"] == mode]
        cases = lambda subset: len({x["case"] for x in subset})
        counts = Counter(x["group"] for x in data)
        out = dict(request=mode, replies=len(data), cases=cases(data),
                   text_pass=sum(r["contains_all"] for r in data),
                   warn=sum(r["grade"] == "WARN" for r in data))
        for group in ("both", "text_only", "warning_only", "neither"):
            out[group] = counts[group]
            out[group + "_cases"] = cases(x for x in data if x["group"] == group)
        out["disagreement_cases"] = cases(x for x in data if x["group"] in ("text_only", "warning_only"))
        yield out


def render(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def main():
    if len(sys.argv) not in (1, 2, 3):
        raise SystemExit("Usage: python3 check.py [replay.jsonl [request-echo.jsonl]]")
    specs, grades, tasks = run_input()

    def verify(path, plan, field):
        with open(path, encoding="utf-8") as file:
            return verify_export(plan, (json.loads(s) for s in file if s.strip()), field)

    outcomes = verify(sys.argv[1], specs, "reply") if len(sys.argv) > 1 else None
    if len(sys.argv) > 2:
        verify(sys.argv[2], tasks, "request")
        print("180 requests echoed exactly. No model or task was graded in that check.")
    rows = compare(specs, grades, outcomes)
    results = list(summary(rows))
    for name, data in [("comparison.csv", rows), ("summary.csv", results)]:
        require(render(data) == (HERE / name).read_text(encoding="utf-8"), "Changed " + name)
    print("Promptfoo output verified." if outcomes else "Local substring replay. No CLI output supplied.")
    for item in results:
        print(item["request"], "replies", item["replies"], "text only", item["text_only"],
              "warning only", item["warning_only"], "cases with disagreement", item["disagreement_cases"])


if __name__ == "__main__":
    main()
