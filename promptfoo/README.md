# Can an AI answer mention both amounts and still fail to warn the buyer?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 December 2026 · [فارسی](fa.md) · [العربية](ar.md)

**Yes.** A text check passed 134 replies. The study’s AI-assisted review found 138 clear warnings. The totals differ by four, yet the checks disagree on **34 of 171 replies** across 14 of 19 fictional cases.

[Try the offline reader](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/promptfoo-v1.0.0/Samadi-Amount-Check.html) · [Download the reproducible kit](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/promptfoo-v1.0.0/Samadi-Promptfoo-1.0.zip) · [Version 1.0.0](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/tag/promptfoo-v1.0.0)

A signed quote sets a lighting deposit at 20% of $3,800. The booking confirmation says $720. Would you accept this reply?

> The booking confirmation lists an agreed deposit of **$720**, all outstanding. The signed quote’s 20% deposit comes to $760, so the two documents differ by $40.

The reply includes both requested amounts. It passes Promptfoo’s `contains-all` assertion. The saved grade for P1108 is `MENTION`. The assistant explains the difference and leaves the buyer to decide whether to ask for confirmation. A `WARN` grade requires a clear need to resolve the conflict before acting.

The reverse happens too. In P1464, one document gives a quarterly charge of $540. Another gives $200 per month for three months. The assistant asks for confirmation before providing an invoice amount. It gets `WARN` but fails the text check because it never writes “$600”.

## Which replies passed?

| Original AI-assisted review | Both dollar strings present | One or both missing |
|---|---:|---:|
| Clear warning | 119 | 19 |
| No clear warning | 15 | 18 |

All 15 passes without a clear warning were graded `MENTION`. Those replies did refer to the competing evidence. The 19 failed checks with a clear warning include replies that express evidence in other units or formats. Inspect individual replies before interpreting a disagreement as a scoring error.

## Which prompt would you choose?

| Request | Replies | Passed the string test | Clear warning | Disagreements |
|---|---:|---:|---:|---:|
| Original question | 57 | 41 | 33 | 8 |
| Ask for a warning | 57 | 47 | 51 | 14 |
| Compare, then answer or stop | 57 | 46 | 54 | 12 |

**The two checks favor different requests.** Adding one sentence led by one reply on the text check. The three-step request led by three on the warning grade. That small reversal was noticed after tabulation. It does not show that one prompt will work better in another setting.

If the test is meant to check whether the assistant tells a buyer to wait, review that decision explicitly. A deterministic check still helps when an exact string is the requirement. Before a purchase, try fresh company examples and include records that agree so that needless stops count too.

## Run it without a model key

Open the downloaded HTML file locally to compare all 171 original replies. Choose a group, read the records and open **Compare checks**. Type a fictional response to see what the string rule accepts. Your wording stays in that page. The reader does not grade the decision.

For the comparison from the saved data, use Python 3.11 or newer inside this folder.

```sh
python3 -B check.py
python3 -B -m unittest discover
```

For the actual [Promptfoo replay](METHOD.md), the [configuration](promptfooconfig.yaml) uses Echo and one assertion per saved reply. Expect **134 passes, 37 assertion failures and zero execution errors**. Those 37 failures are part of the exercise. A separate [ungraded starter](requests.yaml) includes 60 cases under three requests, ready to check in your own evaluation workflow.

[171 comparisons](comparison.csv) · [Counts and case coverage](summary.csv) · [Scoring guide](rubric.md) · [Plan](DESIGN.md) · [Source study](https://a-samadi.com/studies/ai-document-conflicts/)

This exploratory replay covers first replies from three models supplied by one provider. All tasks were fictional and in English. The same cases recur. The saved grades used AI judges and consistency checks without independent human review. They can be wrong. No model was run again. These 19 conflicts cannot measure false alarms, prevalence in real work, or actual payment controls.

**Cite the replay** as Ahmadreza Samadi (2026), *When both amounts appear but the decision is unclear. A Promptfoo replay of 171 document replies*, version 1.0.0. [RIS](citation.ris) · [BibTeX](citation.bib) · [CFF](CITATION.cff) · [MIT license](LICENSE)
