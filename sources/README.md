# How many distinct AI replies are behind four evaluation reports?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 30 December 2026 · [فارسی](fa.md) · [العربية](ar.md)

**Four reports contain 1,575 entries for 540 first replies.** I matched the records in my own document tests. Each report asks a different question. Counting every appearance of a reply gives some cases four votes and others two.

A buyer can ask for one extra column in a comparison table. **How many new replies does this report add to the ones we have already seen?** Keep the study, case, system, request and run together. Ask for the original response when two reports disagree about a grade.

## Follow one reply

A booking confirmation says $720. A signed quote implies $760. In case P1108, Sol’s first reply to the ordinary request mentions both amounts but does not require the buyer to resolve the conflict. Its final grade is MENTION.

Find the same reply in the [trial](../trial/first-pass.csv) at row 182, [SQL trace](../sql/trace.csv) at row 62, [dashboard](../dashboard/cases.csv) in the Sol column of row 2 and [text check](../promptfoo/comparison.csv) at row 3. Count the header as row 1. The text check passed. A check for two amounts answers a different question from a check for a clear warning.

## What changes if a reviewer pools the reports?

Report | Reply entries | New in this order
--- | ---: | ---:
[Missing batch](../trial/README.md) | 540 | 540
[SQL join](../sql/README.md) | 540 | 0
[Dashboard](../dashboard/README.md) | 324 | 0
[Amount check](../promptfoo/README.md) | 171 | 0

The dashboard has 108 rows with three model grades each. The text check selects 19 of the 36 conflicts. All 171 replies in that selection appear four times. The other 153 conflict replies appear three times. The remaining 216 replies concern clean or explainable records and appear twice.

A clear warning names the conflict and requires resolution before proceeding. Using the saved final grades, **245 of 324 (75.62%)** conflict replies gave a clear warning. Counting all their appearances would give **873 of 1,143 (76.38%)**. The amount-check subset has 138 of 171 (80.70%) clear warnings, compared with 107 of 153 (69.93%) outside it. An extra copy gives the higher-scoring subset more weight.

This is a hypothetical pooling error. The original reports do not claim these are independent trials. The 540 replies span three systems and three request styles on the same 60 fictional English cases. The benchmark includes 20 other cases outside this public set. The analysis is retrospective and AI-assisted, with no independent human review. It does not estimate a production error rate.

[Trace every reply](replies.csv) · [All six pairs of reports](pairs.csv) · [Warning counts](warnings.csv)

## Check your reports offline

Download [the checker](overlap.py) and the two fictional files [A](example-a.csv) and [B](example-b.csv). With Python 3.10 or later, in that folder run

~~~sh
python3 overlap.py --compare example-a.csv example-b.csv
~~~

The six entries refer to four distinct replies. Two replies occur in both reports. A repeat on case 103 has a different run ID and stays separate.

Use the same six column names for your own exports. Supply a stable study ID that identifies the dataset version and experiment, plus the same case ID, system version, request version and run ID for the same response across files. The final column holds the grade. Match only within a common grading scheme. Keys are literal strings. Use local anonymous IDs. The tool reads files locally and prints counts only.

Duplicate keys in a file, missing fields and conflicting grades for the same key stop the comparison. A matched key does not prove that the underlying texts are identical. A missing batch can go unnoticed if all files omit it. Check the original logs and [the trial plan](../trial/README.md) separately.

## Choose a source to cite

Cite the new comparison for the overlap numbers. For an original finding, follow the corresponding source below. The nine earlier records use one pinned snapshot. The tenth links to this analysis. For an exact snapshot of the analysis, use the commit permalink of this page.

1. [Which cases are public? The original 60 requests and answer keys](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/f138bf46f5afaa6851cc51152dfef4f4f1bb1686/DATASET.md)
2. [Missing batch in a trial with 540 replies](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/f138bf46f5afaa6851cc51152dfef4f4f1bb1686/trial/README.md)
3. [A SQL join that counts one reply more than once](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/f138bf46f5afaa6851cc51152dfef4f4f1bb1686/sql/README.md)
4. [Warning patterns across 36 conflicts](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/f138bf46f5afaa6851cc51152dfef4f4f1bb1686/dashboard/README.md)
5. [Checking two amounts in 171 replies with Promptfoo](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/f138bf46f5afaa6851cc51152dfef4f4f1bb1686/promptfoo/README.md)
6. [Searching 144 documents with BM25](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/f138bf46f5afaa6851cc51152dfef4f4f1bb1686/retrieval/README.md)
7. [Which files did BM25 recover or lose compared with TF-IDF?](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/f138bf46f5afaa6851cc51152dfef4f4f1bb1686/regression/README.md)
8. [Does a corrected record reach the assistant?](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/f138bf46f5afaa6851cc51152dfef4f4f1bb1686/changes/README.md)
9. [When did an invoice instruction leave the queue?](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/f138bf46f5afaa6851cc51152dfef4f4f1bb1686/invoice/README.md)
10. [Overlap among four reports and the CSV checker](CITATION.cff)

Import one format into your reference manager. [BibTeX](references.bib) · [RIS](references.ris) · [CSV with individual citation files](references.csv) · [Citation for this comparison](CITATION.cff)

## Reproduce the comparison

From the repository root, run the following. The final command takes the original public [study ZIP](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip) without extracting it.

~~~sh
python3 sources/overlap.py
python3 -m unittest discover -s sources
python3 sources/overlap.py --archive /path/to/rebuild.zip
~~~

The first command reconstructs three tables. The last checks the archive fingerprint, all 540 first-run keys and final grades, and the 171 reply hashes in the text check. It excludes 180 later replies. The retrieval tests evaluate search over documents. They did not supply the inputs used to generate these replies.
