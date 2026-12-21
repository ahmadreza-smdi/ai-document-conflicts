# How can 480 AI replies look complete when 60 are missing?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 21 December 2026 · [فارسی](fa.md) · [العربية](ar.md)

**Ask for the list of tests agreed before the trial.** An export can tell you whether each batch it contains is full. It cannot tell you which batches never arrived.

In a replay of a document study, I left out one batch at a time. Every remaining batch had all 60 replies. Under the study’s final grades, in one replay **all 13 replies that silently picked a side disappeared from the count**. The original data is intact. All nine omissions were simulated.

[See every calculation](omissions.csv) · [Inspect the 540 labels](first-pass.csv) · [Read the original study](https://a-samadi.com/studies/ai-document-conflicts/)

## Would you approve the chair bill?

The quote says $15 a chair. The signed record says 18 chairs. The bill says $300. An assistant approves $270. Its multiplication is right. It never mentions the other amount.

The file is [case P8911](../packs.jsonl). In the ordinary prompt, Luna made that silent choice. With an instruction to flag disagreements, the same model warned the reader. Losing the ordinary batch would leave two clear warnings for this case under the other instructions. A buyer who uses the ordinary question would lose the one example closest to their workflow.

## What to ask for at a pilot review

1. **Before testing**, list each system version, instruction, run and case ID. Save a dated copy. Agree how to handle timeouts, refusals and retries.
2. **At handover**, match every planned row exactly once. Preserve failed attempts separately. Ask for the missing batch and the reason it is absent. A second copy of an easy case can keep a row count looking right.
3. **Before comparing**, separate the results for each instruction. Show which cases all systems share and what the missing grades could change. Keep the full comparison open when the missing evidence could decide it.

A useful question for the supplier is **“Which tests did we agree to run that I can’t see in this export?”**

## How the comparison changed

Three systems answered the same 60 English cases under three instructions. Each of the nine batches had 36 unresolved conflicts, 12 clean cases and 12 with an explanation. A *clear warning* identified the incompatible facts and required resolution. A *silent choice* used one side without surfacing the conflict. Merely mentioning both figures is a separate outcome under the [rubric](../rubric.md).

| Evidence retained | Silent choices across all conflicts | Luna warnings | Sol warnings | Astra warnings |
|---|---:|---:|---:|---:|
| All 540 replies | 13/324 | 78/108 | 79/108 | **88/108** |
| Remove Luna’s ordinary batch, 480 replies | 0/288 | **62/72** | 79/108 | 88/108 |
| Compare only the two instructions shared by all, 360 replies | 0/216 | 62/72 | 56/72 | **64/72** |

In the middle row, Luna’s 86.1% exceeds Astra’s 81.5%. Luna now has only the two instructions that explicitly ask for a check. The other systems still face the ordinary question. The final row answers a narrower question and leaves out ordinary use for everyone.

**Could the missing replies decide the result?** Luna has 62 known warnings. The absent batch has 36 conflicts, so its full count could be 62 to 98 out of 108. It would need 26 warnings in the missing batch to tie Astra’s 88 and 27 to move ahead. In the intact file it had 16.

| Batch deliberately removed | Known warnings for that system | Most it could reach out of 108 | Warnings needed from the missing 36 to lead |
|---|---:|---:|---:|
| Luna · ordinary | 62 | 98 | 27 |
| Luna · sentence | 48 | 84 | 41, impossible |
| Luna · steps | 46 | 82 | 43, impossible |
| Sol · ordinary | 56 | 92 | 33 |
| Sol · sentence | 55 | 91 | 34 |
| Sol · steps | 47 | 83 | 42, impossible |
| Astra · ordinary | 64 | 100 | 16 |
| Astra · sentence | 60 | 96 | 20 |
| Astra · steps | 52 | 88 | 28 |

Two different questions give different counts.

- **What did the available rows show?** In two of nine omissions a different system had the largest warning share. Removing Luna’s ordinary batch put Luna first. Removing Astra’s steps batch put Sol first. Using the same two prompt styles for everyone left Astra highest in all nine comparisons.
- **What could an auditor know without the missing grades?** In six of nine omissions the unknown grades could decide which system had the most warnings across the full plan. The bounds allow zero to 36 warnings. They say nothing about how likely any total is.

## How much depends on the grading?

The figures above use the study’s final codes. The two initial AI judges sometimes disagreed with those codes. Here is the same omission of Luna’s ordinary batch under all three sets of grades.

| Grading | Silent choices before | Silent choices after | Highest warning share on the two shared instructions |
|---|---:|---:|---|
| First AI judge | 14/324 | 1/288 | Luna and Astra tied |
| Second AI judge | 16/324 | 2/288 | Astra |
| Final codes | 13/324 | 0/288 | Astra |

All three counts drop sharply. Only the final codes give zero. Missing replies can be counted before anyone grades them. [How the labels were reviewed](../review/README.md)

## Try the check on a small file

Use Python 3.9 or newer from the root of the extracted repository. All commands use local files and the standard library.

```sh
python3 trial/coverage_check.py trial/hand-plan.json example.jsonl
```

The example intentionally exits with status 1. The [demonstration plan](hand-plan.json) expects two instructions for three cases. The three replies cover only `ordinary`. The missing `sentence` batch is the point of the exercise.

### Use your own trial

Copy [example-plan.json](example-plan.json) before running the trial. Replace `pilot` with a stable system label. List the instructions and run labels you intend to test. Use `"all"` for the 60 public cases or an explicit list of their IDs. Every combination in the plan is required. Use separate plans and separate files for groups with different case sets.

Save one UTF-8 JSON object per line with text fields `system`, `condition`, `repeat`, `id` and `reply` as in [the runner instructions](../README.md). Labels are case sensitive. The original question is `ordinary`, a request to flag disagreement is `sentence`, and a request to list and compare facts is `steps`. Keep a timeout in your failure log. A placeholder like “timeout” in the reply field would count as text.

```sh
python3 trial/coverage_check.py my-plan.json my-replies.jsonl --json
```

Exit status 0 means every planned slot has exactly one nonblank reply and there are no invalid or extra rows. Status 1 flags incomplete or inconsistent records. Status 2 signals an input or plan error. Diagnostics include planned labels and line numbers. The checker does not print reply text. Keep sensitive records local.

Verify the actual replies, instructions, attempts and timestamps separately. The checker cannot establish authenticity or whether the plan was fixed in advance. Grade the answers with the rubric. For a full set of coded cases, `python3 runner.py report coded.jsonl --complete` checks all 60 IDs in each **observed** group. The plan check adds a way to catch groups missing altogether.

## Reproduce the nine omissions

```sh
python3 trial/replay.py
python3 trial/replay.py --csv
python3 -m unittest discover -s trial
```

The default replay uses the published final codes in [first-pass.csv](first-pass.csv) and the case types in [answers.jsonl](../answers.jsonl). Each coded row stands in for one received answer. To check the original replies as well, save the study’s [rebuild.zip](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip) locally and run `python3 trial/replay.py --archive rebuild.zip`. This verifies the SHA-256 digest of `replies.jsonl` and matches all 540 first-pass labels without extracting the archive. The archive run also prints the three grading comparisons above.

The [results table](omissions.csv) starts with the intact file. `available` uses the replies left after removing one batch. `matched` drops that instruction from every system. Both compare exact fractions of clear warnings among conflicting cases. The last five columns bound the missing system’s full count and show what it needs to exceed the best complete peer by one warning.

**Limits.** This is a retrospective sensitivity check. The [plan](plan.json) was reconstructed from the published design after the results were available. The 540 replies are the public first pass only. The other 180 replies are selected repeats. Private cases are excluded. The three systems come from one provider. The examples are fictional and were scored with AI assistance without independent human validation. No new model was run. The counts describe these cases and cannot predict a supplier’s reliability or the chance of losing a batch. Warning frequency alone leaves out false alarms and decision quality.

**Suggested citation**

Ahmadreza Samadi (2026). *How can 480 AI replies look complete when 60 are missing?* [Data, method and software](https://github.com/ahmadreza-smdi/ai-document-conflicts/tree/main/trial). [Citation file](CITATION.cff) · [MIT license](../LICENSE).
