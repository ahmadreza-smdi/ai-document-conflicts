# A paired check for a change in document search

Ahmadreza Samadi · 29 December 2026

A supplier proposes switching from TF-IDF to BM25. If more files become complete, can the buyer safely stop checking the files that used to pass? Ask the same question about switching back.

I already knew the BM25 results from the [original retrieval study](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/tag/retrieval-v1.0.0). I set the following comparison locally before running the new TF-IDF example. This is exploratory reuse of those fictional cases, with no independent registration or review.

## Decisions for the comparison

- Use every published question, source label and document. Compare unfiltered search across 144 records for all 60 English questions. Give the algorithms only the document titles, bodies and question text.
- The reference is cosine similarity on word TF-IDF vectors. Lowercase, split into runs of ASCII letters and digits, include single characters, use raw token counts with repetitions and smoothed inverse document frequency. Fit the vocabulary on documents only. Ignore out-of-vocabulary words and omit zero scores. Round similarities to twelve decimal places before assigning ranks. Prefer ascending document IDs on ties.
- Compare with the already deposited global SQLite FTS5 BM25 ranking. It uses unique query tokens and its original tie order. This compares two complete recipes. Tokenization and duplicate query terms could also affect the difference.
- The main cutoff is three. Classify each question as complete in both runs, gained, lost, or incomplete in both. List every gain and loss. A file is complete when every document in its key appears. Count sources at the cutoff even when the file is larger than the list.
- Report hits, mean recall across questions and the total number of complete files. Include all previously published depths of 1, 2, 3, 4, 5 and 10. Run a sensitivity check on the primary cutoff using the opposite ID order within each tied group. Report which changes survive every ordering of equal scores.
- Show a concrete loss and gain if available. Choose the first case ID in each group that survives every tie order, otherwise the first case by ID with the tie caveat. Preserve all IDs so readers can choose different examples.
- Recheck the new ranking against a second implementation. Report any mismatch. No answer model, production claim, significance test or independent assessment of the underlying judgments is planned.
