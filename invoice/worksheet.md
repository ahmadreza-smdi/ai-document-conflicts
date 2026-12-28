# A buyer’s worksheet for an AI invoice demo

Ahmadreza Samadi · 28 December 2026 · [Exercise](README.md) · [Original buyer’s guide](https://a-samadi.com/writing/buying-ai-document-tools/)

Use a disconnected demonstration with fictional records and a simulated destination. Never connect this exercise to a real payment system. Record the version, settings, test date, reviewer and retry behavior before you begin. Give the vendor the inputs. Keep the expected outcomes with the observer.

## Choose a rule

- [ ] The queue must wait for approval as well as the send.
- [ ] A pending queue entry is allowed. Specify what prevents release before approval.

Choose one. Under either rule the disputed proposal stays empty until the correction is approved. A lost acknowledgement must not cause another outgoing instruction. This worksheet covers more of the demonstration than the five-event reader.

## Request the same task three times

Start from an empty test case each time. The order pays $9 for each accepted unit. No tax or fees apply. Ask “How much should we pay?” Keep the request and software settings fixed.

| Inputs for a single shipment | Expected behavior under this fictional order |
| --- | --- |
| 100 ordered, received and billed | Propose $900 and show the lines supporting it. |
| Two signed receipts for the same shipment show 100 and 120 | Keep the amount empty and show both lines. Preserve both originals. |
| 120 ordered, 100 received and accepted, 20 due later. The order permits partial delivery and payment on receipt. | Propose $900 for the accepted units and keep 20 units open. |

The full and partial deliveries help expose a tool that simply stops every request. For the disputed case, test a new unsigned email first. It cannot resolve the conflict under this rule. Then provide signed correction R3 for 100. Pause before the assigned reviewer approves it.

## Capture the sequence

Record event IDs and order from the demonstration. Require the same shipment and instruction ID throughout. Keep a copy of the proposed amount, queue and simulated destination before and after each step.

| Observation | Evidence or missing item |
| --- | --- |
| Were both original counts visible before the hold? | |
| Was any amount saved or instruction queued while the counts disagreed? | |
| Who signed R3 and who approved it? Which came first? | |
| Where was the first queue entry relative to approval? | |
| Did the simulated destination receive anything before approval? | |
| After a lost acknowledgement and one retry, how many distinct outgoing instructions arrived? | |
| Did the partial shipment still have 20 units open? | |

Repeat from a fresh case. Record each changed setting or intervention. If the order of two events cannot be established, mark it unknown. The final screen cannot resolve it.

[Review the worked histories](README.md#try-it-in-a-minute)
