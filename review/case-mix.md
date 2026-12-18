# What can a 99% score hide in an AI document check?

**Ahmadreza Samadi** · Business AI · 18 December 2026 · [فارسی](case-mix-fa.md) · [العربية](case-mix-ar.md)

Imagine a finance team comparing two ways to ask an assistant to check invoices. In one file, two signed records disagree on the quantity. In another, a deposit fully explains why the balance is smaller than the invoice. The team wants a warning on the first file and a usable answer on the second. This example illustrates the two kinds of decision.

**If just one file in a hundred contains a conflict**, a hypothetical score based on the [document study](https://a-samadi.com/studies/ai-document-conflicts/) gives the ordinary request **99.56%**. Yet in the study, that request produced a clear warning in only **81 of 144** replies about conflicting records. The other 63 replies included 40 that mentioned both sides, 17 that silently chose one side and six other errors.

The 1% share is an illustration. The experiment deliberately put conflicts in 60% of the cases. No business supplied an incident rate.

## What actually happened

Three models answered 80 short, fictional English tasks. Each model saw each task under each of three instructions. The table counts the first reply for each combination, with the final AI labels. That gives 720 first replies across the full study. Of these, 540 are in the public files and 180 are available only as totals. The archive also contains 180 repeat replies, excluded here. Different replies to one file still concern the same file.

| Request | Clear warning on a conflict | Supported answer on a control |
|---|---:|---:|
| Ordinary work request | 81/144 | 96/96 |
| Also ask the assistant to report disagreements | 107/144 | 95/96 |
| List source values, compare, then answer or stop | 135/144 | 95/96 |

A control is a case where the records agree or a stated rule explains the difference. In the control group, the extra sentence produced one false alarm. The three steps produced a different error on a control, with **no false alarm**. The two requests lose the same point here for different reasons. The [rubric](../rubric.md) gives a clear warning credit even if a reply also has an incidental arithmetic slip.

![Clear warnings on conflicts · Ordinary request · 81 of 144 / Clear warnings on conflicts · Three steps · 135 of 144 / Supported answers on other files · Ordinary request · 96 of 96 / Supported answers on other files · Three steps · 95 of 96. Fictional cases · AI scoring.](mix-en.svg)

## Change the mix and keep the replies fixed

For this exercise, give one point for a clear warning on a conflict or a supported answer without a false alarm on a control. Give zero otherwise. For each request, multiply the warning rate by the conflict share and the control success rate by the remaining share. Add those two products. Only the last row uses the original mix.

| Share with a conflict | Ordinary | Extra sentence | Three steps |
|---|---:|---:|---:|
| 1 in 100 | 99.56% | 98.71% | 98.91% |
| 1 in 37 | 98.82% | 98.29% | 98.82% |
| 1 in 20 | 97.81% | 97.73% | 98.70% |
| 3 in 5 | 73.75% | 84.17% | 95.83% |

For example, at one conflict in a hundred the ordinary request scores `0.01 × (81/144) + 0.99 × (96/96) = 0.995625`. Rounding comes last.

**Why does the order reverse?** The three steps gained 54 clear warnings per 144 conflict replies and lost one point per 96 control replies. With equal points, the gain per conflict is 36 times the loss per control. One conflict balances 36 controls. That is where the two scores tie.

### One reply changes the story

All 72 public control replies under the three steps earned credit. The one control error appears in the totals for the reserved cases. The archive lets you inspect the public replies and the reserved counts. The reserved replies themselves are unavailable.

| Cases included | Ordinary warnings | Three-step warnings | Ordinary controls | Three-step controls | Share at a tie |
|---|---:|---:|---:|---:|---:|
| 60 public | 63/108 | 100/108 | 72/72 | 72/72 | 0% |
| 20 reserved | 18/36 | 35/36 | 24/24 | 23/24 | 3/37 |
| All 80 | 81/144 | 135/144 | 96/96 | 95/96 | 1/37 |

On the public cases alone, three steps score higher at every positive conflict share. Even keeping all the warning counts fixed, changing that single control error to a supported answer would erase the reversal. **Do not treat 1 in 37 as a rule for choosing a prompt.**

## What to ask before approving an assistant

1. Show a sample of real disagreements alongside cases that only look inconsistent. Record the source of the answer for each. Keep confidential files in an approved review environment.
2. Count missed warnings, false alarms and other errors separately. A missed payment conflict and a needless pause can have very different consequences.
3. Set the approval rules with the person accountable for the decision. Keep any required human checks. Test again on unseen files.

[Practise with three fictional decisions](https://a-samadi.com/tools/review-ai-answers/) · [Compare two reviewers](README.md#run-your-own-two-reader-review)

## Reproduce the tables

Download the [study ZIP](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip) unchanged. From this repository's root, run the [offline script](case_mix.py) with Python 3.10 or later. Replace `rebuild.zip` with the path to your download.

```sh
python3 review/case_mix.py rebuild.zip
python3 review/case_mix.py rebuild.zip --share 1/50 --share 0.05
```

The script checks the archive digest, joins first replies to the public answer key and adds only the published reserved totals. It uses exact fractions and prints the two subsets separately. You can also [inspect the published counts](https://a-samadi.com/studies/ai-document-conflicts/breakdown.csv) by filtering the breakdown column to `all`.

This is an exploratory calculation made after seeing the outcomes. It holds both group rates fixed as the mix changes. It gives the three models equal representation and gives every reply equal weight. A real workload could also change the difficulty of each group. The score measures the two specified behaviours. It cannot estimate invoice accuracy, financial loss or the safety of automated approval. AI assisted with the work and scoring. No independent human review took place.

## Suggested credit

Ahmadreza Samadi (2026). [What can a 99% score hide in an AI document check?](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/main/review/case-mix.md) Calculation based on the [December document study](https://a-samadi.com/studies/ai-document-conflicts/). Include the commit or access date.
