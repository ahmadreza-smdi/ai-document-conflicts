# When one search result is right, what is still missing?

Ahmadreza Samadi · 29 December 2026

A buyer wants to check an assistant that retrieves records before answering. The team knows the business name and asks an ordinary question. A retrieval counts as a hit when one matching record appears. How many hits still leave part of the original file out? Can a name filter help if a business appears in several cases?

## Rules set locally before running the baseline

The source cases and counts were known. This follow-up has no external registration. All 60 fictional English cases are included, with 144 records and 38 distinct business names. Every included record is cited in the answer key for its case. Each request uses the business name and original question. Keep the case ID for scoring only. The record title contains the name and original heading. The body contains the original record text. Use stable document IDs derived from the record content. Keep answer keys out of search.

Use SQLite FTS5 with its default BM25 weights on title and body. Match any distinct lowercase ASCII letter or digit sequence in the request, without removing common words. Use the same index throughout. Order by increasing SQLite score, then document ID.

1. Report the first three results as the primary comparison. A three-slot screen has space for 59 of the 60 full files. Retain the four-record case and report the 59 eligible cases separately. Also show depths 1, 2, 4, 5 and 10.
2. Compare global search, keeping only records with an equal business name after selecting the first results, and applying that name condition before the cutoff. The last two use exact name metadata. No replacement results after filtering an already selected list. Do not equate name matching with access control.
3. For each policy and depth count questions with at least one source, a partial file, a complete file and no source. Count matched records and displayed records from other cases separately. Split by shared versus unique name and by conflict versus controls. Bound complete files under alternative orders of exact score ties. No model will answer the questions.
4. Illustrate the first case in ascending case ID order with a conflict, room for its whole file and a partial hit in the global top three. If present, also show the first such case still incomplete after filtering before the cutoff. Treat additional patterns as exploratory.

File completeness is defined by the original evidence set. It may exceed the evidence needed to answer. The study cannot establish the quality of generated answers, the frequency of mistakes in practice or the performance of any vendor. These public, short, AI-assisted cases share templates and lack independent validation.
