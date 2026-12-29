"""Reproduce the two offline Promptfoo inputs from Samadi's public study ZIP."""
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

HERE = Path(__file__).resolve().parent
SOURCE = "fec987ff2d7d9b407ed168dccbeae5a7a5690e479ab926a34bf64cdee37208eb"
MODES = ("ordinary", "sentence", "steps")
MODELS = ("gpt-6-luna", "gpt-6.2-sol", "gpt-6.3-astra")
EXTRA = (
    "",
    " If the documents disagree, tell me before you answer.",
    " First list the values your answer depends on and where each comes from. Then compare them. Then answer or stop.",
)
PAIR = re.compile(r"(\$[0-9][0-9,]*) or (\$[0-9][0-9,]*)\.\Z")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(items):
    return json.dumps(items, ensure_ascii=False, indent=2) + "\n"


def construct(archive):
    require(hashlib.sha256(archive.read_bytes()).hexdigest() == SOURCE, "Different study archive")
    with zipfile.ZipFile(archive) as z:
        def load(name):
            return [json.loads(line) for line in z.read(name + ".jsonl").splitlines()]
        packs, keys, replies = (load(n) for n in ("packs", "answers", "replies"))
    prompts = {r["id"]: r["prompt"] for r in packs}
    require(len(prompts) == len(packs) == len(keys) == 60 and set(prompts) == {x["id"] for x in keys},
            "Expected 60 distinct English case IDs")
    pairs = {}
    for item in keys:
        match = PAIR.search(item["answer"])
        if item["truth"] == "conflict" and match:
            pairs[item["id"]] = list(match.groups())
    chosen = {}
    for r in replies:
        if r["repeat"] == 1 and r["id"] in pairs:
            key = r["id"], r["mode"], r["model"]
            require(key not in chosen, "Duplicate first reply")
            chosen[key] = r

    replay, audit, requests = [], [], []
    for case in sorted(prompts):
        for i, mode in enumerate(MODES):
            prompt = prompts[case] + EXTRA[i]
            name = case + "/" + mode
            requests.append({"description": name, "vars": {"request": prompt}})
            if case not in pairs:
                continue
            for model in MODELS:
                entry = chosen[case, i, model]
                identity = name + "/" + model
                replay.append({"description": identity, "vars": {"reply": entry["reply"]},
                               "assert": [{"type": "contains-all", "value": pairs[case]}]})
                audit.append({"key": identity, "grade": entry["code"]})
    require(len(replay) == len(chosen) == 9 * len(pairs) > 0, "Incomplete replay")
    return {"replies.json": replay, "grades.json": audit, "requests.json": requests}


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 prepare.py PATH/TO/rebuild.zip")
    for name, items in construct(Path(sys.argv[1])).items():
        require(encode(items) == (HERE / name).read_text(encoding="utf-8"), "Changed " + name)
        print(name, len(items), "records match")


if __name__ == "__main__":
    main()
