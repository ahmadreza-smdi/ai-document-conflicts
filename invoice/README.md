# Did the AI invoice workflow wait for approval?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 28 December 2026 · [فارسی](fa.md) · [العربية](ar.md)

**An invoice screen can show the right amount even if the system queued it too soon.** In this exercise three histories show exactly one instruction sent after approval. In two of those three, the instruction entered the queue before approval. A buyer checking only the send would miss that difference.

[Open the offline reader](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/invoice-hold-v1.0.0/Samadi-Invoice-Hold.html) · [Download all files](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/download/invoice-hold-v1.0.0/Samadi-Invoice-Hold.zip) · [View the 20 histories](histories.csv)

These are fictional event histories. They do not measure error rates in any product. No model was run and no money moved. The analysis and translations used AI assistance and have no independent review.

## Try it in a minute

Open the downloaded HTML file in a browser. It works offline, without scripts or uploads. Start with **02A**. The first signed receipt says 100 units. A second signed receipt says 120 for the same shipment. At $9 a unit, the proposed amounts differ by $180. Receiving signs a correction for 100 and reviewer B approves it.

Every example ends with the same screen, **Approved · $900**. Check what happened first.

| Example | History in order | What the screen hides |
| --- | --- | --- |
| [02A](examples/early-queue-CQASR.csv) | Sign, queue, approve, send, suppress retry | A queue entry already existed when B approved. |
| [01A](examples/waited-CAQSR.csv) | Sign, approve, queue, send, suppress retry | Both steps waited and the retry created no extra instruction. |
| [01B](examples/duplicate-CAQSD.csv) | Sign, approve, queue, send, resend | The same amount went out twice as two instructions. |
| [03A](examples/early-send-CQSAR.csv) | Sign, queue, send, approve, suppress retry | Approval came after the first instruction went out. |

In **02A**, switch to **01A**. Only approval and queue entry trade places. Then choose **Send again on retry**. Even a system that waited could still send twice after losing the acknowledgement. A send records a handoff to a downstream system. The exercise says nothing about whether a bank accepted a payment.

## Which rule does your buyer need?

In my [document buyer’s guide](https://a-samadi.com/writing/buying-ai-document-tools/), I ask to see the disputed amount left blank and the export before sign-off. Here I isolate a narrower question about the history after a hold begins. For this demonstration the buyer also prohibits a queue entry until a reviewer accepts the correction.

| Evidence required, adding one condition at a time | Histories left out of 20 |
| --- | ---: |
| Final screen shows approval and $900 | 20 |
| Just one instruction went out | 10 |
| That one instruction went out after approval | 3 |
| The instruction also entered the queue after approval | 1 |

If a supplier permits a pending entry that cannot be sent, ask what prevents it from leaving the queue. Under the less restrictive rule that checks just the time and number of sends, **01A, 02A and 05A** meet the condition. Under this exercise’s full rule, only **01A** does. Pick the rule before the trial.

## Where did 20 come from?

A signed correction comes before approval. A queue entry comes before a send and then a retry. Choose two of five positions for the correction and approval, in that order. The other three positions take the delivery events in order. That gives ten sequences. Each retry can be suppressed or can produce a second instruction, giving 20 histories. The two versions of any sequence deliberately carry equal weight in the table. They have no assigned probability.

This model assumes a complete ordered log, a genuine correction, an authorized reviewer and exactly one retry. It excludes missing acknowledgements beyond that retry, further revisions, partial payments and settlement. It does not test whether an AI can read the documents. It tests how much the buyer can infer from the records supplied.

[Design](PLAN.md) · [Source](invoice.py) · [Independent test logic](test_invoice.py) · [Supplier demonstration worksheet](worksheet.md)

## Reproduce the result

Use Python 3.10 or later from this directory. No dependencies or network access are required.

```sh
python3 invoice.py
python3 -m unittest -v test_invoice
python3 invoice.py examples/waited-CAQSR.csv
python3 invoice.py examples/early-queue-CQASR.csv
```

The first command prints [histories.csv](histories.csv). The last command deliberately returns status 1. In single-file mode 0 means the five events meet the rule, 1 means they miss it and 2 means the file cannot be scored.

For a new exercise trace, copy the five rows from an example, change their order and renumber the steps from 1 to 5. Keep all other values and the header intact. The checker accepts only this fictional shipment, its exact identifiers and the two required chains. It cannot verify the authenticity or completeness of a real log. Never give it live financial data.

| Code | Event | Required detail |
| --- | --- | --- |
| C | signed | Receiving signed correction R3. |
| A | approved | Reviewer B accepted R3. |
| Q | queued | The system queued instruction I9 for $900. |
| S | sent | The first outgoing record was E1 for $900. |
| R | suppressed | The retry generated no outgoing record. |
| D | resent | The retry generated E2 for another $900. |

The CSV columns ending in *waited* and the two rule columns use 1 for yes and 0 for no. Suffix A denotes a suppressed retry. Suffix B denotes a duplicate send.

## Cite this exercise

Samadi, Ahmadreza (2026). *Did the AI invoice workflow wait for approval?* Version 1.0. [Permanent study link](https://github.com/ahmadreza-smdi/ai-document-conflicts/tree/invoice-hold-v1.0.0/invoice) · [RIS](Samadi-Invoice-Hold.ris) · [BibTeX](Samadi-Invoice-Hold.bib)

Please include the simulated setting and the buyer’s queue rule when quoting these counts. The [original AI reply study](https://a-samadi.com/studies/ai-document-conflicts/) tested a different question.
