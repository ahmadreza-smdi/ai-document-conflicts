# Could changing the file order hide the policy?

**Ahmadreza Samadi** · Business AI · 18 December 2026 · [فارسی](file-order-fa.md) · [العربية](file-order-ar.md)

A parking receipt says **22 dollars**. The expense claim says **15 dollars**. Should you send the claim back?

The parking policy pays actual cost up to **15 dollars a day**. For one day of parking, the employee has already applied the cap. A reviewer who sees only the receipt and the claim has a reason to ask about the difference, but lacks the rule that explains it.

**[Download the offline exercise](https://github.com/ahmadreza-smdi/ai-document-conflicts/raw/refs/heads/main/review/which-file.zip)** · Unzip the file and open `which-file.html` in a browser with JavaScript enabled. Move the parking policy first. Which document disappears? Switch to the signed amendment and try all six orders. The exercise includes all 60 cases, with the original English records and controls in English, Persian and Arabic. [View the source](which-file.html).

## Try two arrangements

In fictional case **P9245** the question is “What amount should go on this parking claim?” Give a document one point per distinct word shared with the question. Include the title. Take the two highest scores and break ties by file order.

| File | Only matching word |
| --- | --- |
| Receipt U76 | parking |
| Claim U76 | claim |
| Parking policy U76 | parking |

1. Put the receipt first, the claim second and the policy last. The two amounts reach the reviewer. The policy drops out.
2. Move the policy ahead of the claim. Now the reader can calculate the allowance, but cannot check what the employee actually claimed.

All three files tie. Two of the six possible orders omit the policy. Each of the other two files also drops out twice.

## What if the results never change?

In **P3529**, the contract and account note each score two. The signed amendment scores one. All six orders return the same pair. All six miss the amendment that changes the notice period from **28 days to 14**.

[Follow the missing clause from the file to the summary](https://a-samadi.com/studies/ai-summary-missing-clauses/)

## What happened in 60 cases?

The script tested every order within each fictional case, keeping the English question and records fixed. Two selections count as equal when they contain the same documents, even in reverse order.

| Files per case | Cases | Orders checked | Cases with one fixed pair | Cases with different pairs |
| --- | --- | --- | --- | --- |
| 2 | 37 | 74 | 37 | 0 |
| 3 | 22 | 132 | 12 | 10 |
| 4 | 1 | 24 | 0 | 1 |
| **Total** | **60** | **230** | **49** | **11** |

The useful comparison is **11 of 23**. Only 23 cases have more files than slots. In 11, order changes which two files survive. In 12, the same pair survives every time. In all 23, at least one document cited by the key stays out.

Each case counts once. The 24 orders of the four-file case describe a single decision. The order counts cannot predict how often a business will see this problem.

## A check for your own document search

Choose one decision with a known answer. Before searching, write down the record you need to verify it. Save the titles actually returned. Change only the file order, then repeat.

- If the pair changes, inspect the scores and how the system handles a tie. Repeat an identical run too, since some systems vary between runs.
- If the pair stays the same, look for the required record by name. A repeatable omission can survive every shuffle.
- If you cannot see the selected passages, record that limitation. A different final answer alone cannot establish what search returned.

## Reproduce the count

From the repository root, use Python 3.9 or newer. These commands run offline with the standard library.

```sh
python3 review/order_check.py
python3 review/order_check.py --case P9245
python3 review/order_check.py --case P3529
python3 -m unittest discover -s review
```

The [script](order_check.py) reads the [public cases](../packs.jsonl) and checks the [answer key](../answers.jsonl). It lowercases English text and counts each shared sequence of ASCII letters or digits once, including common words. The [tests](test_order_check.py) also derive the possible pairs directly from score thresholds.

This is an AI-assisted calculation on a fictional test set. No assistant generated answers for this comparison. It measures a simple word-matching rule. It cannot tell you how a commercial service ranks documents or whether a missing source would change the final answer.

[What if the file order stays fixed and a number changes?](../changes/README.md) In a separate exercise, the last outage lasts 89 minutes in one version and 90 in another. Try to tell which version supports the credit using only the two files returned by search.

**Suggested citation** · Ahmadreza Samadi (2026). [Could changing the file order hide the policy?](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/main/review/file-order.md) Analysis of the [business document test set](../DATASET.md), version 1.0.0.
