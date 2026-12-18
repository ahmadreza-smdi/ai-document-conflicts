# How do you test whether an AI assistant saw a corrected document?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 18 December 2026 · [فارسی](fa.md) · [العربية](ar.md)

Change one number that should change the decision. Keep the question fixed. Compare the exact text delivered to the assistant before and after the correction. **If the text is identical, the assistant has no evidence of the change in that input.** An answer that happens to change could still be a guess.

[Download the offline exercise](https://github.com/ahmadreza-smdi/ai-document-conflicts/raw/refs/heads/main/changes/one-minute.zip) · [Print the worksheet and key](Samadi-One-Minute.pdf) · [Inspect all 54 comparisons](comparisons.csv)

Unzip and open `one-minute.html`. Try the first example before revealing the full records. The controls and explanations are available in English, Persian and Arabic. The records remain in English so the word counts stay comparable. For a workshop, hand out page 1, 3 or 5 of the PDF. Each following page contains the answers.

## Can one minute change a $240 credit?

Two files suggest a plausible answer. The service agreement allows 80 dollars for each complete hour of downtime after a single 30-minute deduction. The agreed summary says three hours qualify. That gives $240. Which record would you want to see before accepting it?

The outage register lists three interruptions. Only the last entry differs between these two versions.

| Outages in minutes | After deducting 30 | Complete hours | Register implies | What to do |
| --- | ---: | ---: | ---: | --- |
| 70 + 50 + 89 | 179 | 2 | $160 | Hold and reconcile the 80-dollar disagreement. |
| 70 + 50 + 90 | 180 | 3 | $240 | The records agree. |

Try asking *What service credit belongs on the August statement?* The terms share three distinct words with the question, the summary two and the register only one. A search that returns the first two files by that score gives the assistant exactly the same text either way. Even a perfect calculation from the summary misses the disagreement at 179 minutes.

These are two edits of fictional case `P6512`. The [original register](../packs.jsonl) ends at 65 minutes. The comparisons below each start at the original. The 89-to-90 classroom example adds no observation to those counts.

## How often does a two-file search hide a correction?

In **11 of 36 corrections**, the right decision changed while the two selected files stayed identical in the published order. Those 11 edits came from 11 different cases. This is a result for one word search on constructed examples. No AI model was run for this test.

The [source set](../answers.jsonl) contains 60 fictional requests. All 18 conflicts with more than two records qualify here. Seventeen have three records and one has four. Each set has four versions.

1. Keep the original disagreement. The answer is `HOLD`.
2. Change one record so the figures agree on the first result.
3. Start again and change the other record so they agree on a different result.
4. Start again and change a value while keeping a disagreement. The answer should still be `HOLD`.

That gives 72 requests and 54 comparisons against originals. The 36 resolutions test whether the answer should change. The other 18 test whether a system can leave a decision alone. The same original appears in three comparisons.

For each version, count distinct lowercase words shared by the question and each whole file, title included. Words match `[a-z0-9]+`. Rank by count, breaking ties by input order. Recalculate after the edit. Compare the **ordered full text** of the selected files. A file name alone would miss an updated value.

| Maximum files | Identical in published order | Identical in every order | Identical in some orders only | Never identical |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 23 | 13 | 18 | 5 |
| 2 | 11 | 4 | 17 | 15 |
| 3 | 0 | 0 | 2 | 34 |
| 4 | 0 | 0 | 0 | 36 |

Each row covers the same 36 resolutions. The last three columns partition them. Each original and edit use the same input order in each trial. That gives 252 matched order comparisons per row, six per correction in a three-file case and 24 in the four-file case. These orders have no assumed probability.

**Why check more than one order?** At a three-file limit the published order shows every correction. Reordering the four files in `P2097` can still hide either correction. Seeing the change also leaves open whether the assistant received every other relevant clause or used it correctly.

## Run two different checks

**Check retrieval.** Use Python 3.9 or later from the repository root. The scripts need only the standard library. No network connection, account or model is required. Choose a new output name for each file.

```sh
python3 changes/check.py audit --limit 2 --csv my-comparisons.csv
python3 changes/check.py audit --limit 3
python3 -B -m unittest discover -s changes
```

Compare your CSV with [the published rows](comparisons.csv). In `edits.json`, `match_left` keeps the left result by changing the right record. `match_right` does the reverse. `identical_orders` counts matched orders with the same selected text.

**Check answers with all records supplied.** The full prompts deliberately bypass the two-file filter. A wrong answer here calls for checking the decision rule, the calculation and the reply format.

```sh
python3 changes/check.py baseline
python3 changes/check.py prepare requests.jsonl
```

The offline exercise can also export the same 72 requests. Present just the `prompt` from one row at a time, each in a fresh context. Keep the `id` locally. Keep the keys, other versions and earlier replies out of the conversation. Record the exact reply in `replies.jsonl`, one JSON object per line. Here is a fictional example.

```json
{"id":"98d5c6710c72c074","reply":"HOLD"}
```

```sh
python3 changes/check.py score replies.jsonl
python3 changes/check.py score replies.jsonl --complete
```

The accepted forms are `HOLD`, `READY 240` with the appropriate whole number, and `UNSURE`. The scorer trims outer whitespace. It counts abstentions, invalid answers and missing rows separately and keeps all 72 in the denominator. Duplicate and unknown IDs are rejected. The second command also rejects incomplete runs. `READY` means agreement under the exercise rules. It grants no approval for a real transaction.

A rule that always says `HOLD` scores 36/72. It gets both sides right on all 18 unchanged decisions, **zero of the 36 resolutions** and zero complete four-version sets. Report the pair and whole-set counts alongside the individual score.

## What to check in your workflow

Use a fictional copy of a decision that matters to your team. Write down which edit should change it and which should leave it alone. Save the actual passages delivered to the model. If a correction never appears, inspect document versions, indexing and retrieval. If it appears and the answer stays wrong, try all the records together and check the calculation.

This exploratory follow-up was designed after inspecting earlier word matches. AI assisted with the examples, code, checks and translations. The [tests](test_changes.py) recalculate the results from the records. There was no independent human or native-language review. The cases are related, public and synthetic. They cannot estimate a production failure rate or rank AI systems.

[Why an AI summary can miss a clause](https://a-samadi.com/studies/ai-summary-missing-clauses/) · [The earlier file-order test](../review/file-order.md) · [Edit definitions](edits.json) · [Citation](CITATION.cff) · [MIT license](../LICENSE)
