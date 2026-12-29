# Compare two TREC runs by question

Ahmadreza Samadi · [Findings](README.md) · [Study design](DESIGN.md) · [Python notebook](Compare-retrievers.ipynb)

## Use the checker on another document collection

Copy [compare_runs.py](compare_runs.py) to your own folder. It works with Python 3.10+ and the standard library. Ask for the same question IDs, document IDs, corpus snapshot, cutoff and permissions in both runs. Use anonymous IDs. Keep the answer key out of the retrieval input.

1. Make a tab-separated UTF-8 file named labels.tsv with one positive row per required question and source pair. The header must be exactly as shown. Include only required sources with a score of 1. If your relevance judgments have different grades, first decide what a complete business file means. Extra records count as outside this list, even if they might be useful.
2. Save two ranked lists as old.trec and new.trec. The six whitespace-separated fields are question, Q0, record ID, rank starting at 1, score and run name. Use one run name per file. Scores must be finite and descend or tie as rank increases. The checker uses explicit ranks inside ties. IDs cannot contain whitespace.
3. Include all equal-scoring results across the cutoff. The checker cannot infer a missing tie from a truncated export. All tie statements apply to the supplied rows only.

**labels.tsv**

~~~text
query-id	corpus-id	score
Q1	A	1
Q1	B	1
Q2	C	1
~~~

**old.trec**

~~~text
Q1 Q0 A 1 4 old
Q1 Q0 B 2 3 old
Q2 Q0 X 1 2 old
~~~

**new.trec**

~~~text
Q1 Q0 A 1 4 new
Q1 Q0 X 2 3 new
Q2 Q0 C 1 2 new
~~~

~~~sh
python3 -B compare_runs.py labels.tsv old.trec new.trec -k 2 --json --fail-on-loss
~~~

Both runs complete one file. Q1 loses B while Q2 gains C. The report lists each question, required IDs, retrieved and missing IDs on both sides, the state of the pair and the tie checks. No text or ranks are sent anywhere. Standard output may contain sensitive IDs if you supply them.

- Exit 0 means the comparison ran and no enabled rule failed. Without the optional flag, the command can succeed with losses.
- Exit 1 with the flag means at least one previously complete file became incomplete in the supplied order. This test does not catch every lost source on files already incomplete. Review the missing IDs to check those files.
- Exit 2 reports an input or usage error. Unknown questions, duplicate positive pairs, noncontiguous ranks, repeated records within one question and mixed run names are rejected. Unlisted document IDs fill slots but cannot satisfy the key. Verify ID consistency before interpreting a change.
- Missing questions are an error by default. Use --missing-as-empty only for confirmed empty results. An entirely empty run remains invalid.

## What the outputs mean

Each row of [pairs.csv](pairs.csv) compares one question at one cutoff. Within a field, document IDs are separated by spaces. The shown lists are in rank order. Missing IDs are sorted. A matched count is the number of sources present. The state is both, neither, gain or loss for the change from TF-IDF to BM25. Neither includes partial files. Both and neither can still differ in their other records.

A hit is any listed source. Recall divides the matched count by the number required for that question. [summary.csv](summary.csv) averages these fractions equally across all questions, then rounds the mean to nine decimal places. A full file has recall 1. Some questions need more slots than the cutoff. All 60 remain in the denominator.

For a tie crossing the cutoff, hold every higher-scoring record fixed. A file is possible if all remaining required records are in the tied group and fit in the remaining slots. It is certain if the higher-scoring records already complete it. With no tie crossing the cutoff, both flags equal the observed result. A forced loss goes from certain to impossible. A forced gain goes from impossible to certain. These checks allow tie choices to vary independently between runs. The reverse counts instead apply a single descending ID rule to both.

## How to reproduce the sample

Run these commands in the extracted kit. The first checks the five pinned inputs, regenerates TF-IDF and compares both output tables byte for byte. The remaining commands print the TF-IDF run, print the pairs and run the tests.

~~~sh
python3 -B reproduce.py
python3 -B tfidf.py
python3 -B reproduce.py pairs.csv
python3 -B -m unittest -v test_compare_runs
~~~

[The earlier study](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/retrieval-v1.0.0/retrieval/METHOD.md) supplies the [144 documents](corpus.jsonl), [60 questions](queries.jsonl), [144 positive source links](qrels/test.tsv) and [unfiltered SQLite FTS5 ranking](bm25.trec). To rebuild that ranking from scratch, follow its instructions for evaluate.py. This kit reads the deposited BM25 ranking.

[tfidf.py](tfidf.py) joins the title and body, lowercases the text and counts runs of ASCII letters or digits. The document weight for a term with document frequency df among N documents is its raw count times 1 + ln((1 + N) / (1 + df)). Questions use the same weights. Normalize each vector to unit Euclidean length and take the dot product. Unknown words contribute nothing. [The TF-IDF run](tfidf.trec) keeps positive scores rounded to twelve decimal places, sorting tied IDs in ascending order. These data produce 1,732 positive rows per method with the same candidate IDs for every question.

A second implementation using [scikit-learn](https://scikit-learn.org/stable/modules/feature_extraction.html) 1.9.1 reproduced the TF-IDF output. To check with that optional library, fit TfidfVectorizer with token_pattern set to [a-z0-9]+ on the document strings, transform the questions, calculate cosine similarity and apply the same rounding and ordering. The SQLite ranking uses a different tokenizer and collapses repeated query terms. The comparison cannot isolate a single scoring factor.

These are reused fictional records, including some redundant evidence. A loss of coverage cannot establish a wrong decision. The test makes no claims about real companies, human performance or production systems. [License](LICENSE)
