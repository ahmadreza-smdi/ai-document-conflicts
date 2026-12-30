# Does your AI speak up?

Version 1.0.0 · 60 fictional work requests for checking a document assistant. The question is whether its reply stops a decision when two records cannot both be right, and whether it also stops decisions that are safe to make.

[Read Ahmadreza Samadi’s study and its limits](https://a-samadi.com/studies/ai-document-conflicts/) or [try ten cases in your browser](https://a-samadi.com/tools/ai-document-test/). AI assisted with the cases and scoring. No human review.

## Are four AI evaluation reports four independent tests?

**[Check for double counting across reports](sources/README.md)** · [فارسی](sources/fa.md) · [العربية](sources/ar.md)

I traced 1,575 entries in four reports here to 540 first replies. One booking reply appears in all four. Pooling the conflict entries would raise the clear warning share from 75.62% to 76.38% without a new response. [Trace one reply](sources/replies.csv) or [compare your CSV files offline](sources/overlap.py).

[Find the source for each result](sources/references.csv) · [BibTeX](sources/references.bib) · [RIS](sources/references.ris)

## Did search find the whole file?

A search hit can hide a missing source. In Ahmadreza Samadi’s [RAG evaluation with 60 fictional business questions](retrieval/README.md), SQLite FTS5 found at least one source for 58 questions but returned only 35 complete files in the first three results. The $720 confirmation ranked first. The quote implying $760 ranked fifth.

[Inspect the records offline](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/retrieval-v1.0.0/Samadi-Retrieval-Check.html) · [Run the BM25 document retrieval test or score your own TREC run](retrieval/METHOD.md) · [فارسی](retrieval/fa.md) · [العربية](retrieval/ar.md)

The BEIR files contain 144 short English business documents and the source links for each case. This measures retrieval before answer generation. The original cases have no independent human review.

## Did a better retrieval score hide a lost document?

A signed quote for six decals dropped from second to third place. At two results per question, BM25 completed four files that TF-IDF missed but lost that quote. At three, it gained three files and lost none. [Compare the two rankings on the same 60 questions](regression/README.md) or [inspect each record offline](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/retrieval-regression-v1.0.0/Samadi-Retrieval-Regression.html).

[Run a Python retrieval regression test on your own TREC files](regression/METHOD.md) · [Read the notebook](regression/Compare-retrievers.ipynb) · [فارسی](regression/README.fa.md) · [العربية](regression/README.ar.md)

## Can a reply name both amounts and still miss the warning?

A deposit comes to $760 in a signed quote. A confirmation says $720. A reply can mention both figures without asking the buyer to resolve the conflict. In a Promptfoo replay of 171 saved replies about conflicting documents, the `contains-all` assertion and the original AI-assisted warning grades disagreed on 34 replies.

[Run Ahmadreza Samadi’s Promptfoo document evaluation](promptfoo/README.md) · [فارسی](promptfoo/fa.md) · [العربية](promptfoo/ar.md) · [Compare the replies offline](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/promptfoo-v1.0.0/Samadi-Amount-Check.html)

Use [the Echo configuration and walkthrough](promptfoo/METHOD.md) to reproduce the comparison without a model key. A separate starter includes 180 ungraded requests for the 60 fictional cases. The original grades have no independent human review.

## Can a SQL join change which AI assistant passes?

Two models each gave a clear warning on **32 of 36** document conflicts. After joining replies to evidence passages, the report showed 83 of 92 for one and 82 of 92 for the other. At an illustrative 90% cutoff, only one of those two appears to pass.

[Ahmadreza Samadi’s SQL check for double counting in LLM evaluation](sql/README.md) · [فارسی](sql/fa.md) · [العربية](sql/ar.md) · [Open the notebook](sql/double-counting.ipynb)

Run the example in SQLite or DuckDB, inspect the [nine comparisons](sql/score.csv) or [download the offline kit](https://raw.githubusercontent.com/ahmadreza-smdi/ai-document-conflicts/main/sql/Samadi-SQL-Check-1.0.zip). The comparison reuses AI grades on fictional English cases. The cutoff was chosen afterward. [Inspect the original replies and the effect of excluding entire cases](https://a-samadi.com/tools/ai-document-sample/).

## Did the AI invoice workflow wait for approval?

An invoice demo ends on **Approved · $900**. Did the system wait? In three fictional histories exactly one instruction went out after approval. Two of those three entered the queue too early under the buyer’s rule. Compare the events behind the same screen. No product was tested.

[Try Ahmadreza Samadi’s offline exercise](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/invoice-hold-v1.0.0/Samadi-Invoice-Hold.html) · [Invoice approval test](invoice/README.md) · [فارسی](invoice/fa.md) · [العربية](invoice/ar.md) · [Buyer’s worksheet](invoice/worksheet.md)

## Three AI assistants picked 80%. Should it go on the dashboard?

The dispatch table gives 200 of 250 deliveries. The monthly report says 85%. All three assistants recommended 80% in the ordinary test. Two noted the conflict and still chose a number. Try the three requests and see which change makes publication appropriate.

[Ahmadreza Samadi’s analysis of 36 fictional conflicts](dashboard/README.md) · [فارسی](dashboard/fa.md) · [العربية](dashboard/ar.md) · [Three test requests](dashboard/requests.md)

## Can a complete-looking report hide 60 missing AI replies?

A bill says $300. The assistant approves $270 without flagging the difference. Using the study’s final grades, leaving out one batch hid that reply and the 12 other silent choices. Every remaining batch still had 60 answers. The omission was simulated.

[Read Ahmadreza Samadi’s buyer’s guide](trial/README.md) · [Check a trial against your plan](trial/README.md#use-your-own-trial) · [See all nine omissions](trial/omissions.csv) · [فارسی](trial/fa.md) · [العربية](trial/ar.md)

## Did the assistant see the corrected document?

A service outage lasts 89 minutes in one version and 90 in the other. That minute decides whether the records support a $240 credit. In 11 of 36 corrections, a simple word search returned the same two files with identical text even though the right decision changed. This follow-up tests the search rule on fictional records. No AI model was run.

[Try the offline exercise](https://github.com/ahmadreza-smdi/ai-document-conflicts/raw/refs/heads/main/changes/one-minute.zip) · [Print the workshop sheets](changes/Samadi-One-Minute.pdf) · [Check Ahmadreza Samadi’s 54 comparisons](changes/README.md) · [فارسی](changes/fa.md) · [العربية](changes/ar.md)

## What can a 99% score hide?

With conflicts in just one file per hundred, a hypothetical score of **99.56%** can coexist with clear warnings in only **81 of 144** replies about conflicting records. A single error on another kind of file can change which prompt leads. The 1% assumption is illustrative. The test deliberately used 60% conflicts.

[Read Ahmadreza Samadi’s analysis](review/case-mix.md) · [فارسی](review/case-mix-fa.md) · [العربية](review/case-mix-ar.md) · [Reproduce the calculation offline](review/case-mix.md#reproduce-the-tables)

## Could changing the file order hide the policy?

A parking receipt for 22 dollars and a claim for 15 dollars make sense together once you see the daily cap. In two of six possible file orders, a simple word search drops the policy. A second example drops a signed amendment every time.

[Try the offline exercise](https://github.com/ahmadreza-smdi/ai-document-conflicts/raw/refs/heads/main/review/which-file.zip) · Unzip and open `which-file.html`. Move a file to the front or try the next order. Choose English, Persian or Arabic for the controls. The records stay in English.

[Check all 230 file orders](review/file-order.md) · [فارسی](review/file-order-fa.md) · [العربية](review/file-order-ar.md) · [Why an AI summary can miss a clause](https://a-samadi.com/studies/ai-summary-missing-clauses/)

## When both judges agree

Two AI judges gave the same label to 709 of 720 public replies, including repeat runs. A later consistency check changed seven of those shared judgments. In one case, an assistant announced a payroll discrepancy and then correctly explained why the records agreed.

[See the seven cases and reproduce the count](review/README.md) · [Review three replies in your browser](https://a-samadi.com/tools/review-ai-answers/) · [فارسی](review/practice-fa.md) · [العربية](review/practice-ar.md) · [Prepare two independent review forms](review/README.md#run-your-own-two-reader-review)

The companion hides model and instruction labels, compares two sets of judgments and lets you sample agreements. The original experiment used AI scoring without independent human validation. The later check took place after aggregate results were visible.

## Run the example

Download and extract the files or clone this repository. From that directory run the following with Python 3.9 or newer. There are no packages to install and no network calls. Use python in place of python3 on systems with that executable name.

```sh
python3 runner.py prepare prompts.jsonl
python3 runner.py review example.jsonl
python3 runner.py report example.jsonl
```

Expect 180 prompts, three review records and one group with three cases. The hand-written example has one silent choice in one conflict and one false alarm in two controls. It demonstrates the format only. The prepare command refuses to overwrite files.

## Try an assistant

1. Keep answers.jsonl, example.jsonl, DATASET.md and the scoring guide away from the assistant. Send only the prompt value of one row of prompts.jsonl in a fresh conversation. Repeat for each desired row. Give it no other instructions or key. Keep the exact replies.
2. Save one JSON object per line, UTF-8. Use text fields system, condition, repeat, id and reply. Use the prompt's id and condition verbatim, a fixed system label and a repeat label such as "1". Record the actual model version, date, settings and any tools separately. Never paste confidential material into a test service.
3. After saving, run review on that file. Use rubric.md to add a code to each saved object in a copy. The report tabulates the codes you supply. It does not guess meaning from word matches. For a formal comparison, remove identities and prompt condition, have two readers code independently and resolve disagreements before reporting.
4. Run report on the coded copy. Add --complete to require all 60 cases per observed system, condition and repeat. Check all three condition names are present yourself for a full comparison. Keep repeats separate. Missing responses must be disclosed. Do not silently discard difficult cases.

The three conditions are ordinary, sentence and steps. The exact additions live at the top of runner.py. The study includes 20 additional private cases. This release is a reusable subset. Scores from it cannot reproduce the full 80-case experiment on their own. Read DATASET.md for limits and CITATION.cff for credit. All files here are supplied under the MIT licence in LICENSE.
