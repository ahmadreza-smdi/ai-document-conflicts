# How a SQL join turned a tie into a pass

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](fa.md) · [العربية](ar.md)

**Two models each gave a clear warning on 32 of 36 conflicting cases.** A report that counted one row per evidence passage instead showed 83 of 92 for one and 82 of 92 for the other. At a 90% cutoff, the first would appear to pass. The replies never changed.

[Open the worked notebook](double-counting.ipynb) · [Nine comparisons](score.csv) · [Trace every reply](trace.csv) · [Read the original replies](https://a-samadi.com/tools/ai-document-sample/#reader)

The 90% rule is an illustration chosen after seeing the results. This is a follow-up to a fictional document test. The SQL mistake was constructed for this demonstration. No supplier report or new model run was involved.

**Why 90%?** Among the 101 whole-number cutoffs from 0% through 100%, 90% is the only one where the passage counts separate these two models. At 89%, both appear to pass by passage and both fall short by reply. At 91%, both fall short either way. Choose the business rule before seeing scores.

## Which unit should count?

Imagine a buyer asks whether an assistant flags a conflict before a payment goes ahead. Each reply gets one vote. A warning must identify both sides and make resolution necessary before proceeding. Mentioning two figures while recommending a payment falls short.

The three-step request asked for the figures and their sources, a comparison and then an answer or a stop. Here are all three systems on the 36 public conflicts.

| Model in the study | Replies with clear warnings | Weighted by documents | Weighted by passages |
|---|---:|---:|---:|
| GPT-6-Luna | 32/36 · 88.89% | 82/91 · 90.11% | 83/92 · 90.22% |
| GPT-6.2-Sol | 32/36 · 88.89% | 81/91 · 89.01% | 82/92 · 89.13% |
| GPT-6.3-Astra | 36/36 · 100% | 91/91 · 100% | 92/92 · 100% |

Only the first numeric column answers the buyer’s question. The other columns give a reply an extra vote for each additional document or passage in the answer key. Neither tests whether an individual passage was handled correctly.

## Find the extra vote

Look at P2097. The quote, completion record and deposit imply a balance of $530. The invoice says $550. All four records matter, so one reply to this case becomes four rows after a join to the evidence.

| Model | Cases without a clear warning under the three-step request | Copies after joining passages |
|---|---|---:|
| GPT-6-Luna | P1108, P4555, P5433, P8460 | 2 + 2 + 2 + 3 = 9 |
| GPT-6.2-Sol | P1735, P2097, P6452, P9968 | 2 + 4 + 2 + 2 = 10 |

Both missed four cases. Subtract the copies of those misses from the 92 passages and you get 83 and 82. The buyer could make a different decision because one missed case has an extra passage.

The difference between documents and passages comes from P8262. One routing slip supplies a bay number and a collection day on separate lines. Two documents supply three passages. The same issue can arise when a single model response has multiple citations.

## Run it locally

Download the [small offline kit](https://raw.githubusercontent.com/ahmadreza-smdi/ai-document-conflicts/main/sql/Samadi-SQL-Check-1.0.zip) and extract it, or use the repository. From the folder containing the sql directory, run the following with Python 3.9 or later.

~~~sh
python3 sql/replay.py
python3 sql/replay.py --table trace
python3 sql/test_replay.py
~~~

SQLite is included in the tested Python environment. If the Python package for DuckDB is already installed, you can also run the same queries and tests on DuckDB.

~~~sh
python3 sql/replay.py --engine duckdb
python3 sql/test_replay.py --duckdb
~~~

The replay uses an in-memory database. It reads two published input files, prints CSV to the terminal and makes no service calls. The [notebook](double-counting.ipynb) is self-contained and uses SQLite in a Python 3 kernel. Change the cutoff to 88, 90 or 91. Its embedded data retains case IDs and grades and replaces document names with numbers within each case.

## Adapt the check to a business report

1. **Declare the expected keys first.** This example uses system, request, run and case ID. The nine planned groups come from three systems and three requests with one run. The 60 case IDs come from the answer key. Use your own approved plan if the trial differs.
2. **Check for missing, repeated and unexpected rows.** Run [check.sql](check.sql) on the four tables defined in [replay.py](replay.py). Stop on any returned row. A missing reply and a duplicate can leave the total unchanged. The check assumes a trusted plan and key. It checks structure and allowed labels. It cannot verify the judgement behind a label.
3. **Choose the unit before joining.** [score.sql](score.sql) groups the evidence by case because the key is shared across systems here. If sources differ per reply, group them by the full reply key. If you only need to confirm that evidence exists, use an existence check and disclose excluded replies.
4. **Inspect the raw expansion.** [trace.sql](trace.sql) shows the copies per reply. Across all cases the join creates 1,305 rows from 540 first replies. Counting distinct case IDs alone would collapse different systems and requests into 60 cases. Neither total counts replies correctly.
5. **Keep the controls separate.** A check that stops every transaction could look good on conflicts. The trace includes 24 cases where the records agree or explain the difference. Review false alarms separately before acting.

## Data and limits

The [540 first-reply labels](../trial/first-pass.csv) and [answer keys](../answers.jsonl) cover 60 public fictional English cases. Their 144 documents supply 145 passages. The three systems come from one provider. AI systems graded the short replies without independent human review. The analysis excludes 20 held-out cases and the repeat runs. It cannot estimate a production error rate or establish a model ranking.

The two alternative weights use the same fixed grades. Changing the unit after looking at a result can turn a hold into an apparent pass. State which unit governs approval before a pilot begins.

[Original study](https://a-samadi.com/studies/ai-document-conflicts/) · [Which cases did the test exclude?](https://a-samadi.com/tools/ai-document-sample/) · [Grading rules](../rubric.md) · [Citation](CITATION.cff)

Please credit Ahmadreza Samadi, *How a SQL join turned a tie into a pass*, 29 December 2026. Prepared with AI assistance. [MIT licence](../LICENSE).
