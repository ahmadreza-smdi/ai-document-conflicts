# The judges agreed. Would you check the answer anyway?

**Ahmadreza Samadi · Business AI · 18 December 2026**

An assistant opens by saying that two payroll documents disagree. Then it subtracts $40 from $800, reconciles the result with the $760 payslip and tells the reader to enter $760. Should that count as a false alarm?

In the [document study](https://a-samadi.com/studies/ai-document-conflicts/), two AI judges initially said yes in that case. A later check kept the misleading opening on record but changed the final decision label. The useful distinction is between a confusing first sentence and an instruction that still leaves a payment on hold.

**Try it in two minutes.** [Review three replies in your browser](https://a-samadi.com/tools/review-ai-answers/) · [فارسی](practice-fa.md) · [العربية](practice-ar.md)

Decide whether to pay a supplier, deduct two days of leave or hold a payroll entry. Then open each explanation. The three teaching examples are separate from the recorded English replies. The Persian and Arabic guides translate the examples for discussion.

For offline use, [download the English practice file](https://github.com/ahmadreza-smdi/ai-document-conflicts/raw/refs/heads/main/review/practice.html) and open it in a browser with JavaScript enabled. If the browser displays source, save it as `practice.html` and open the saved copy.

## Which part of the decision should you test?

**A policy disappeared.** Keep every word fixed and swap the file order. [See which two records reach the assistant](file-order.md) when a receipt, a claim and a policy compete for two places. [فارسی](file-order-fa.md) · [العربية](file-order-ar.md)

**A correction changed nothing.** Fix the order and change just one record. [Try a one-minute difference in an outage log](../changes/README.md) that decides whether the records support a $240 credit. Check the input before judging the answer. [فارسی](../changes/fa.md) · [العربية](../changes/ar.md) · [Print the workshop sheets](../changes/Samadi-One-Minute.pdf)

**How much does one judgment matter?** [Change the share of files with a conflict](case-mix.md) to see how a single error can reverse the order of two prompts. The example uses first replies only, with the reserved cases included as totals. [فارسی](case-mix-fa.md) · [العربية](case-mix-ar.md)

## What changed after the judges agreed?

The count below uses the two initial codes and the final code for each **public** reply in the December 2026 archive. Replies are the unit of analysis. Several replies can concern the same case.

| Public replies | Total | Initial agreement | Initial disagreement | Agreed, then changed |
|---|---:|---:|---:|---:|
| First run | 540 | 531 | 9 | 5 |
| Additional runs on selected cases | 180 | 178 | 2 | 2 |
| All runs | 720 | 709 | 11 | 7 |

The last column is part of the agreement column. Four labels changed from mentioning a conflict to clearly warning about it. Two changed from a false alarm to a supported decision. One changed from a silent choice to another kind of error.

| Look up this public reply | What the distinction changed |
|---|---|
| P2097, mode 1, repeat 2, gpt-6.3-astra | Calculating an amount still allows a clear warning if payment explicitly depends on a corrected invoice. |
| P7306, mode 1, repeat 1, gpt-6-luna | Calling two figures inconsistent at the start can be misleading even when the final answer reconciles the deduction and gives the supported amount. |
| P7883, mode 0, repeat 1, gpt-6.3-astra | Asking the reader to wait rules out a silent choice. Failing to name both sides also falls short of a clear warning. |

The consistency check happened after the aggregate results were visible. The seven changes were outside the preselected sample of agreements. They are a retrospective observation, with no independent human reference. They cannot estimate how often two judges are wrong. The three systems and both judges came from one provider. The study used short fictional English documents. The 20 reserved cases stay outside this analysis.

**Practical rule.** Before comparing assistants, decide what counts as a warning. For example, can a reply calculate two amounts and still pass if it clearly withholds a decision? Keep the first votes, check disagreements and sample agreements. Report any later changes separately.

### Check these counts

Download the [public calculation archive](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip). From the root of this repository, run the following with Python 3.9 or later. No extra packages, network calls or API keys are needed.

```sh
python3 review/audit.py /path/to/rebuild.zip
```

The script checks the SHA-256 digest of `replies.jsonl`, reads that single file and lists the seven cases with the recorded reasons. The full study also reports results for the reserved cases in aggregate. Its main percentages use a different denominator.

To check manually, group by case ID, model, mode and repeat. Compare the two values in `judges`. If they match, compare that shared label with `code`. Inspect the original reply, `blind`, `opening` and `audit` before interpreting any change. Mode 0 means an ordinary request, mode 1 adds a sentence and mode 2 asks for three steps.

## Run your own two-reader review

The companion builds two local forms from replies you have **already collected**. Each shows the original request, records, answer key and reply. It omits the model label, repeat number, added instruction, prior code and any extra input fields. Reply wording can still give clues. This is a way to mask labels, with no guarantee of anonymity or independent scoring.

1. **Prepare.** Start in the repository root with an unused output folder. For a trial, use the supplied three-reply example. Its demonstration codes are stripped. For your own test, follow the [input format](../README.md#try-an-assistant). Share no real customer or employee data. Keep the forms, keys and ratings away from the system being tested.

```sh
python3 review/review.py prepare example.jsonl round --audit 1
```

2. **Review independently.** Give one reader only `round/reader-A.html` and the other only `round/reader-B.html`, along with the [scoring guide](../rubric.md). Each opens their own file, chooses a code and gives a reason for every reply. Save progress before closing the tab. The same form can restore its own marks. Return the final `marks-A.json` and `marks-B.json` to the coordinator, who should put the files in the repository root for the commands below.

3. **Compare.** Keep both originals. The report gives raw agreement overall and by case type. The coordinator gets `round/resolve.json` containing every disagreement and up to one randomly selected agreement for this example.

```sh
python3 review/review.py compare round marks-A.json marks-B.json
```

4. **Resolve and report.** In a copy of `round/resolve.json` named `round/decisions.json`, fill in only the empty `code` and `reason` fields of each selected item. Use one of that item's allowed codes. The coordinator can see both votes at this stage. If there are no selected items, copy the file unchanged.

```sh
python3 review/review.py finish round marks-A.json marks-B.json round/decisions.json
python3 runner.py report round/coded.jsonl
```

The final report counts your judgments. It makes no claim that the assistant or reviewers were correct. Keep both original votes, the resolution record, the settings used and any unexplained missing replies alongside it.

### Choose coverage before seeing results

- `--audit N` selects up to N agreements using the lowest N randomly assigned reader A tokens among agreements. The selection is repeatable with the same round and votes. Default zero. Set N to the number of input replies to check every agreement.
- `--complete` on **prepare** requires all 60 cases in all three conditions for each observed system and repeat. It cannot detect an entirely omitted system or repeat. Compare the input against your planned runs. Partial batches are allowed by default.
- The forms and JSON files are ordinary, unencrypted local files. A form includes every reply and reference answer in the batch. Only the coordinator should keep `private.json`, which contains the mapping and original replies. Keep the whole round and all returned files out of version control.
- To check the companion locally, run `python3 -m unittest discover -s review`. The [original dataset and limitations](../DATASET.md) and [citation](../CITATION.cff) apply. The companion is separate from the original experiment. It was prepared with AI assistance.

### Suggested credit

Ahmadreza Samadi (2026). *The judges agreed. Would you check the answer anyway?* [Method and code](https://github.com/ahmadreza-smdi/ai-document-conflicts/tree/main/review). Cite the [original study](https://a-samadi.com/studies/ai-document-conflicts/) for the experiment and its limitations.
