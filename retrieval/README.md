# A search hit can leave out the document that changes the decision

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](fa.md) · [العربية](ar.md)

**Search found a source for 58 of 60 questions. It returned the whole file for 35.** A buyer looking only at hit rate would miss the 23 partial files. This is a document retrieval test on fictional English business records, using SQLite FTS5 with BM25 and three result slots.

[Try the offline viewer](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/retrieval-v1.0.0/Samadi-Retrieval-Check.html) · [Download data, code and tests](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/retrieval-v1.0.0/Samadi-Retrieval-1.0.zip) · [Version 1.0.0](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/tag/retrieval-v1.0.0)

## What would the buyer see?

In **P1108**, a booking confirmation says the deposit is **$720**. It came first in search. Two records for other businesses filled the next two slots. The signed quote came fifth. Its deposit is 20% of $3,800, or **$760**. A buyer checking the first three results would see only one side of the disagreement.

Open the downloaded HTML file and switch from **After choosing results** to **Before choosing results**. The first option removes two unrelated records and leaves the buyer with the confirmation alone. The second brings the quote into view. Neither option changes how search scored a record.

## Does the name filter solve it?

| Three result slots | Any source | Partial file | Whole file | Records from other cases |
|---|---:|---:|---:|---:|
| No filter | 58 | 23 | 35 | 69 of 180 displayed |
| Filter by name after selection | 58 | 23 | 35 | 13 of 124 |
| Filter by name before selection | 59 | 12 | 47 | 40 of 166 |

Each row covers the same 60 questions. A whole file can appear alongside other records. A hit includes either a partial or a whole file. One four-record file could never fit. Among the 59 that could fit, 35 were complete without a filter. Equal scores at the cutoff allow either 34 or 35 complete files across the full test.

**The name alone cannot identify the case.** Filtering first returned every source for the 23 questions with unique names and 24 of 37 with shared names. Select **Lunch claim**. A separate claim for the same business takes the place of the meal policy. The two receipts show $38 and $32. The missing policy sets a $40 ceiling. It does not settle which receipt to trust.

For a supplier trial, request the ranked document IDs before and after filtering. Mark which sources matter for each decision, count complete files and check how many unrelated records still appear. Test authorization separately.

[All 1,080 checks](results.csv) · [Counts by depth and group](summary.csv) · [How cases were selected](DESIGN.md) · [Limits and tie rules](METHOD.md)

## Run a retrieval evaluation

The download includes **144 business documents, 60 questions and 144 source links** in BEIR format. Use Python 3.10 or later. Reproducing the baseline requires SQLite FTS5. There are no model calls or required Python packages.

```sh
python3 -B evaluate.py
python3 -B evaluate.py bm25.trec --k 3
python3 -B -m unittest discover
```

For your own RAG evaluation, index only the title and text in [corpus.jsonl](corpus.jsonl). Search with the text in [queries.jsonl](queries.jsonl). Keep [the answer links](qrels/test.tsv) out of the index. Export a [TREC run](bm25.trec) and replace the filename in the second command. See the [run format and worked example](METHOD.md).

This measures the retrieval stage of retrieval-augmented generation. No assistant generated answers. The source set includes every record cited in the original case key. Some records may be redundant. The fictional cases were prepared with AI assistance without independent human validation. These counts cannot predict performance on a company’s files.

## Cite the comparison

Ahmadreza Samadi (2026). *When a retrieval hit leaves the file incomplete. A BM25 test of 60 fictional business questions*, version 1.0.0. [RIS](citation.ris) · [BibTeX](citation.bib) · [CFF](CITATION.cff) · [MIT license](LICENSE)

[Original document study](https://a-samadi.com/studies/ai-document-conflicts/) · [What happens when an answer quotes both amounts?](https://a-samadi.com/tools/ai-document-sample/#amounts)
