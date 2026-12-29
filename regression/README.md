# Can retrieval improve and still lose a signed quote?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · [فارسی](README.fa.md) · [العربية](README.ar.md)

A buyer asks how much to put on a job sheet for six window decals. The acceptance says $180. The signed quote gives $30 each. Both searches find the acceptance first. One puts the signed quote second and the other puts it third. **How many results will the assistant get?**

[Compare the records offline](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/retrieval-regression-v1.0.0/Samadi-Retrieval-Regression.html) · [Read the Python notebook with its results](Compare-retrievers.ipynb) · [Download the full kit](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/retrieval-regression-v1.0.0/Samadi-Retrieval-Regression-1.0.zip)

## What changed when we switched from TF-IDF to BM25?

We tested the same 60 fictional English questions against the same 144 records. A complete file means the search returned every document listed for that question. Other records can also appear.

| Result limit | Complete with TF-IDF | Complete with BM25 | Gained | Lost | Complete with both | Incomplete with both |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 0 | 0 | 60 |
| 2 | 22 | 25 | 4 | 1 | 21 | 34 |
| 3 | 32 | 35 | 3 | 0 | 32 | 25 |
| 4 | 35 | 38 | 3 | 0 | 35 | 22 |
| 5 | 39 | 44 | 5 | 0 | 39 | 16 |
| 10 | 51 | 51 | 0 | 0 | 51 | 9 |

**Three results, the main test.** BM25 kept all 32 complete files and added three. Mean recall rose from 76.11% to 79.72%. In P8460, a dispatch record moved from fourth to third. It says 13 bundles of 20 posters. The completion record says 270. A buyer can now see the disagreement between 260 and 270. Only two gains hold under every ordering of tied scores. Reverse the order in P8891 to see a weekly brief disappear.

**Two results, a secondary test.** The net gain was also three. This time four files became complete and one lost a source. The quote in P6477 fell behind a poster order for a different business. Six times $30 is still $180. A lost source can matter for verification even when it would leave the amount unchanged.

**One name, opposite outcomes.** Both P6477 and P5433 involve Mosspurl. The decals lost a source. The renewal gained its service schedule. One total for that business could conceal both changes.

[Inspect all 360 pairs](pairs.csv) · [Download the six totals](summary.csv) · [Why the result limit matters](https://a-samadi.com/tools/rag-hit-rate/)

## Run a retrieval regression test

Extract the ZIP and open a terminal in its folder. Use Python 3.10 or later. No API key, model or external Python package is required for the commands.

~~~sh
python3 -B reproduce.py
python3 -B compare_runs.py qrels/test.tsv tfidf.trec bm25.trec -k 3
python3 -B compare_runs.py qrels/test.tsv tfidf.trec bm25.trec -k 2 --fail-on-loss
~~~

The last command deliberately returns exit code 1 for P6477. That is a request to review the case. Decide whether each source is necessary before adopting that rule. A zero exit code only addresses the selected check. [Use your own TREC files and positive source key](METHOD.md) or [read the tests](test_compare_runs.py).

## Scope and citation

The original BM25 results were already known. We fixed the new comparison rules locally before running TF-IDF. This is a follow-up on one small public fixture. The two recipes handle repeated query words differently. Some sources may be redundant. The test measures retrieval only. We did not generate answers or measure supplier performance. The cases were prepared with AI assistance without independent human review.

[Design](DESIGN.md) · [Original retrieval study](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/retrieval-v1.0.0/retrieval/README.md) · [Tagged release](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/tag/retrieval-regression-v1.0.0)

Ahmadreza Samadi (2026). *When a retrieval score improves, which documents disappear? Comparing TF-IDF and BM25 on 60 fictional questions*. Version 1.0.0. [RIS](citation.ris) · [BibTeX](citation.bib) · [CFF](CITATION.cff) · [MIT license](LICENSE)
