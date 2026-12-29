# Reproduce the 171-reply Promptfoo comparison

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [English](README.md) · [فارسی](fa.md) · [العربية](ar.md) · [Release](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/tag/promptfoo-v1.0.0)

The kit contains two separate exercises. The first checks archived responses against two literal strings. The second prints ungraded prompts for anyone adapting the cases to a new evaluation. Both configurations use the [Echo provider](https://www.promptfoo.dev/docs/providers/echo/). Keep the two exercises separate. The first contains model replies and expected amounts.

## 1. Read the stored data locally

Use this folder in the repository or extract the release ZIP. Python 3.11 or newer needs no extra packages.

```sh
python3 -B check.py
python3 -B -m unittest discover
```

This replays the string comparison and checks both result tables. To reproduce the three input files too, download the [original experiment archive](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip) and run the following command from this directory. The script reads selected files directly from the ZIP and rejects a different archive digest.

```sh
python3 -B prepare.py /path/to/rebuild.zip
```

[prepare.py](prepare.py) selects all 19 conflicts with an answer key ending in two dollar amounts joined by “ or ” and a final period. For each of three requests and three models it uses only the first saved reply. Grade labels come from the final `code` field. All 19 cases occur nine times. The request names are `ordinary`, `sentence` and `steps`. The records and replies are in English. See the [analysis plan](DESIGN.md) and [original grading rules](rubric.md).

## 2. Run the exact assertion in Promptfoo

The reference run used Node.js 24.23.0, Promptfoo 0.128.0 and Python 3.13.18. Use a disposable working copy. Installation requires network access. The following shell commands use the locally installed CLI. The replay itself was tested with network access blocked, with no API key and no remote model. There is no need to run an account setup or share a report.

```sh
npm install --ignore-scripts --no-audit --no-fund --save-exact promptfoo@0.128.0
export PROMPTFOO_DISABLE_TELEMETRY=1
export PROMPTFOO_DISABLE_UPDATE=1
export PROMPTFOO_DISABLE_SHARING=1
PF=./node_modules/.bin/promptfoo
status=0
"$PF" eval -c promptfooconfig.yaml --no-write --no-table --no-cache --no-share --no-progress-bar -o replay.jsonl || status=$?
test "$status" -eq 100 && python3 -B check.py replay.jsonl
```

**Exit 100 is expected for this specific version and replay.** It reports 37 failed assertions. Require the separate Python verification as well. A nonzero exit alone does not demonstrate a successful run. Use a fresh output filename if repeating a run. Keep saved reports local.

[replies.json](replies.json) supplies one saved reply and one [contains-all assertion](https://www.promptfoo.dev/docs/configuration/expected-outputs/deterministic/) per test. It checks literal substrings. Order does not matter. A comma or currency symbol can matter. A longer number containing the requested text can also match. [grades.json](grades.json) stays outside the Promptfoo configuration. The replay never asks an AI to evaluate itself.

[check.py](check.py) reads the [JSONL output](https://www.promptfoo.dev/docs/configuration/outputs/). It joins rows by case ID, request and model instead of row position. It verifies the provider, original variables, rendered prompt, echoed reply, exact assertion, status and result. A missing, duplicate, altered or errored row stops the comparison. It also recomputes the string rule and compares the resulting rows and summary with the shipped CSV files. The check verifies the exported contents. It does not authenticate who produced them.

## 3. Try the 180 ungraded requests

With the same installation, run the second configuration.

```sh
"$PF" eval -c requests.yaml --no-write --no-table --no-cache --no-share --no-progress-bar -o requests-echo.jsonl
python3 -B check.py replay.jsonl requests-echo.jsonl
```

This time Echo should return **180 unchanged prompts**. The success count only confirms that the requests made the round trip. The configuration has no assertions. It says nothing about an assistant’s quality.

For a new trial, copy only [requests.json](requests.json) and [requests.yaml](requests.yaml) into an isolated folder. Use a provider you are authorized to test. Changing providers may transmit data or incur costs. The `request` variable is the complete input. Keep the case ID and request type in the description for the review. Do not send the answer key or the recorded replies to the system under test.

Use [the original runner and scoring guide](https://github.com/ahmadreza-smdi/ai-document-conflicts/tree/promptfoo-v1.0.0) to review new replies. The full public set has 36 conflicts and 24 controls. Count clear warnings on conflicts and false alarms on controls separately. The [comparison table](comparison.csv) applies to the archived 19-case subset only.

## 4. Interpret the results

A clear warning requires a conflict and a decision that waits for resolution. The text rule asks only whether both dollar strings occur. Seven distinct cases contained at least one text-only pass. Ten had a warning without a text pass. Three belong to both groups, leaving 14 distinct cases with any disagreement. The groups in [summary.csv](summary.csv) count replies and distinct cases separately.

This extension reuses the public fictional data under its [MIT license](LICENSE). The grades have no independent human review. The calculation is reproducible and the grading judgments remain open to challenge.
