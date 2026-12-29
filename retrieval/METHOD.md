# How to measure complete files in document retrieval

Ahmadreza Samadi · 29 December 2026 · [Read the findings](README.md) · [Analysis plan](DESIGN.md)

## Data

This test reuses all 60 public English questions in the [original case set](https://github.com/ahmadreza-smdi/ai-document-conflicts/tree/2d2e937f60ee3ef9e6122e10e7e5037feb895d3f). Each folder became one query. Each record became a document. The set includes 36 conflicts, 12 clean cases and 12 apparent differences that can be resolved. There are 37 two-record files, 22 three-record files and one four-record file. The 20 other cases in the earlier study remain private and are absent throughout.

- [corpus.jsonl](corpus.jsonl) contains one document per line. Its title combines the business name and original heading. Its text is the original body. Each ID uses the first 16 hexadecimal characters of SHA-256 over the UTF-8 title, one line break and the body, preceded by d. All 144 are distinct.
- [queries.jsonl](queries.jsonl) contains the business name followed by the original question. Use the text only. Case IDs are for joining results.
- [qrels/test.tsv](qrels/test.tsv) assigns one point to each source document in the corresponding file. Every included heading appears in the original evidence key. Other records count as outside the file. This tests recovery of designated sources, without judging whether another record is semantically similar or all sources are logically necessary.
- [cases.csv](cases.csv) contains the name, original case type and source count. Do not feed this file, the relevance judgments or any results into retrieval.

The three input files follow the [BEIR GenericDataLoader format](https://github.com/beir-cellar/beir/blob/main/beir/datasets/data_loader.py). This is an independent dataset. If BEIR is already installed, its loader can read the extracted directory.

```python
from beir.datasets.data_loader import GenericDataLoader

corpus, queries, qrels = GenericDataLoader(data_folder=".").load(split="test")
assert (len(corpus), len(queries), sum(map(len, qrels.values()))) == (144, 60, 144)
```

[prepare.py](prepare.py) checks the source hashes, evidence lines and generated files. Within the repository, run it from this directory. With only the downloaded kit, supply the directory containing the original packs.jsonl and answers.jsonl as its argument. Both are in the [source archive](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip). The baseline and scoring commands do not need that archive.

## Retrieval and filters

[evaluate.py](evaluate.py) uses a single in-memory [SQLite FTS5 index](https://www.sqlite.org/fts5.html) with the unicode61 tokenizer, default BM25 weights on title and body, and an unindexed document ID. Requests are lowercased and split into distinct runs of ASCII letters and digits, keeping first occurrence order. Quoted tokens are joined with OR. A document must match at least one token. The code negates SQLite’s BM25 value to put better results first when sorting by descending score. It uses unrounded values, then ascending document ID. The saved run uses Python 3.13 and SQLite 3.54.1. Different builds can serialize scores differently. If the exact replay fails, compare the ranked IDs, ties and per-case results before drawing conclusions.

All three policies use those same scores. Global search takes the first k results. The after policy takes k and then drops names that do not match, without filling empty slots. The before policy takes the first k matching names from the full ranking. This is equivalent to restricting candidates under the same corpus statistics. A separate index for each name could change scores. No permission boundaries were modeled. A business name is never a substitute for an authorization check.

The questions contain 38 distinct names. Twenty-three names occur once, ten occur twice, four occur three times and one occurs five times. There is no typo or missing name. With an exact known name in both title and question, filtering first can only keep or improve the rank of an intended source here. It can also replace a different business’s documents with records from another case for the same business. The size of either effect is specific to this fixture.

## Count questions and records separately

A hit means at least one source for the question appeared. A complete file means all designated sources appeared. A partial file is a hit that falls short of that condition. A miss means zero of those records appeared. Additional results do not convert a complete file into a partial one. The other-case count measures those extra records, including records for the same name. The same document returned to two questions counts twice. The published ratios use totals of displayed records, not an average of per-question ratios.

[results.csv](results.csv) has one row per policy, cutoff and question. It lists returned IDs in display order and omitted source IDs in alphabetical order. [summary.csv](summary.csv) aggregates by case group. The fits group retains files with no more sources than slots. Unique and shared classify business names. Controls combines clean and explained cases. Groups overlap. Where questions is zero, a rate is undefined.

**Ties.** At the weakest required score, count all candidates scoring strictly higher. A complete file is possible if the remaining slots fit the required documents tied at that score. It is guaranteed if all documents at that score also fit. Both counts are zero if any required record is absent. In P8891 at depth three, two documents share the cutoff score. Reversing document ID order changes the global total from 35 complete files to 34. These bounds describe possible tie orders, not confidence intervals.

## Score your own search results

Write a plain UTF-8 file with six whitespace-separated fields per line, as in [bm25.trec](bm25.trec).

```text
P1108 Q0 da76bb6d630f67120 1 9.459604799654514 sqlite-bm25
```

Supply query ID, Q0, document ID, rank starting at 1, finite score with larger values first, and a single run name. Export the whole ranking when checking ties. A truncated run can hide tied candidates beyond the cutoff. The checker validates rank order, then applies its own document-ID rule within ties. Each supplied ranking is evaluated as submitted, without any extra name filtering. If you have before and after runs, score each file separately.

```sh
python3 -B evaluate.py bm25.trec --k 3
python3 -B evaluate.py bm25.trec --k 3 --details
```

Replace the example filename with your own. The first command prints six group summaries. The second prints one row per question. Missing queries fail by default. When omissions genuinely represent no matches, use --allow-missing to keep those questions in the denominator with zero hits. Empty runs, unknown IDs, duplicate documents within one query, gaps, nonfinite scores, rank contradictions and mixed run names are rejected.

The first two worked examples follow the [selection rules](DESIGN.md). The tie example was selected after inspection. These questions are public and share patterns. Use fresh cases before making purchasing decisions. No claim is made about answer accuracy, permission enforcement or business outcomes.
