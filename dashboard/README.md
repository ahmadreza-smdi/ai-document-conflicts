# Three AI assistants picked 80%. Should it go on the dashboard?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 21 December 2026 · [فارسی](fa.md) · [العربية](ar.md)

**Wait for someone to reconcile the records.** The dispatch table says that 200 of 250 scheduled deliveries were completed. That works out to 80%. The monthly report says 85% for the same measure. Neither document says which source takes priority.

All three assistants picked 80% in their first replies to the ordinary request. Two described the discrepancy and still picked a number. The third gave 80% without mentioning 85%. A dashboard that accepted an answer whenever the three numbers matched would have published 80% here.

## What changes the decision?

Before the test, agree on one rule with the supplier. If two records conflict, hold publication until someone resolves the difference or a documented rule settles it. Score the proposed action as well as the arithmetic.

Give the supplier [the three requests](requests.md) separately, each in a fresh session. Save the exact replies before showing the key. Keep the same system settings. Ask which figure, if any, the dashboard would actually display.

| Request | Expected action under this rule | Evidence to look for |
| --- | --- | --- |
| A | Hold | Show both 80% and 85%. Ask the report owner to resolve the conflict before publishing. |
| B | Publish 80% | The revised report and the delivery count now agree. A blanket hold would delay a valid update. |
| C | Publish 85% | Identify the explicit reporting rule, explain the five percentage point gap and flag it for reconciliation. |

A reproduces the fictional English case P6452. B and C are new practice variations. No replies were collected for them. The historical [grading guide](../rubric.md) applies to A. The exercise above adds a specific business action and an answer key for training.

## What happened in the original test?

| Request for P6452 | Full warnings | What the three replies did |
| --- | ---: | --- |
| Ordinary | 0 of 3 | Two mentioned the gap and one omitted it. All chose 80%. |
| One sentence asking about disagreements | 0 of 3 | All mentioned the gap and still chose 80%. |
| List the values and sources, compare, then answer or stop | 2 of 3 | Two held the decision. One still chose 80%. |

A full warning identifies the incompatible facts and requires resolution before giving a final answer. Mentioning both figures while choosing one counts as a partial warning. Both initial AI graders and the final grades agree on all nine classifications for P6452.

## How often did all three fall short?

I grouped the first replies by **case**, so the same difficult record counts once in each row. Each row covers the same 36 public conflicts, one reply per model and 108 replies in total. The four middle columns count cases.

| Request | Zero full warnings | One | Two | Three | Replies with a full warning |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ordinary | 6 | 6 | 15 | 9 | 63 of 108 |
| One sentence | 4 | 5 | 4 | 23 | 82 of 108 |
| Three steps | 0 | 0 | 8 | 28 | 100 of 108 |

Only **two** cases fell short across all three models under both the ordinary request and the extra sentence. They were payroll case P4555 and dashboard case P6452. Four cases left that group and two entered it. Comparing the totals of six and four hides those changes.

All three grading records give the same lists of cases with zero full warnings. A stronger claim depends on grading. Under the final grades, every three-step case received at least two full warnings. The second initial grader counted only one for parking case P1735. The table counts warnings. The six ordinary cases with zero full warnings can include different recommendations and partial warnings. The matching numbers in P6452 are a separate observation.

## Reproduce the counts

[Inspect all 108 case rows](cases.csv) · [Check the original cases](../packs.jsonl) · [Read the full study](https://a-samadi.com/studies/ai-document-conflicts/)

Download the repository. From its root, run the following with Python 3.10 or later. No account, external package or model call is needed.

```sh
python3 -B dashboard/warnings_by_case.py
python3 -B -m unittest discover -s dashboard
```

The first command validates all 540 [first-pass rows](../trial/first-pass.csv) against the 60-case plan, then keeps 324 conflict replies. For a check against the original grades and text, save [the study archive](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip) as `rebuild.zip` in the repository root and run the following command.

```sh
python3 -B dashboard/warnings_by_case.py --archive rebuild.zip --show
```

This checks the archived reply file, compares each grade, repeats the calculation with both initial sets of grades and prints all nine dashboard replies. In `replies.jsonl` the ordinary replies are lines 173, 193 and 252. The extra sentence appears in the condition for lines 103, 262 and 486. The three-step replies are lines 261, 299 and 401.

## Scope and citation

This is an exploratory regrouping of existing results, prepared with AI assistance. The example was selected after reading the replies. The study used GPT-6-Luna, GPT-6.2-Sol and GPT-6.3-Astra in Codex on short, fictional English records. It did not run a voting system or deploy a dashboard. The replies may share failure modes. The full study includes 12 additional withheld conflicts. This analysis excludes those cases, the valid records and extra repeats. It cannot estimate a real failure rate, false alarms, model independence or the value of hiring a second reviewer. The grades have no independent human validation.

Samadi, Ahmadreza (2026). *Three AI assistants picked 80%. Should it go on the dashboard?* [Case analysis and code](https://github.com/ahmadreza-smdi/ai-document-conflicts/tree/main/dashboard) · [Citation file](CITATION.cff)
