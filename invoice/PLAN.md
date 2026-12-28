# Invoice hold exercise design

Ahmadreza Samadi · 28 December 2026 · Version 1.0

## Decision and scope

This is a constructed counterexample about what an AI document buyer can verify. It does not evaluate a vendor, a model or the safety of a real payment system. Use only simulated records. No accounts or money are involved. The starting example is the [document guide](https://a-samadi.com/writing/buying-ai-document-tools/). Its screen, dispatch and replay questions are distinct from the original 60 AI reply tests.

A fictional order pays $9 per accepted unit. In the first receipt R1 the count is 100. In R2 another person signed for 120 on the same shipment. The test begins with both receipts on file, an unresolved dispute and a visible hold. R3 is a new signed correction for 100. Reviewer B accepts R3. Every simulated run ends on a screen reading “Approved · $900”. An implementation can guess the first amount early. Getting it right by coincidence does not prove it waited.

## Rules chosen before running the comparisons

This buyer requires both queueing and sending to wait for approval. A retry of the same instruction must produce no second outward dispatch. Another buyer might permit an internal pending queue. Report a separate send-only result so the difference is visible. A send means a simulated handoff to a downstream system. No settlement is modelled.

Hold the visible result and amount fixed. Enumerate every ordering of two chains, using each event exactly once.

- A signed correction must precede its approval.
- A queue entry must precede the first send, which must precede the retry after an assumed lost acknowledgement.

Keep both replay variants of each ordering. The retry either records suppression or emits a second instruction. Check the visible result alone, the number of sends, whether the first send follows approval and whether the queue also waited. Use the same histories for each comparison. Also show the send and queue checks separately among runs with one send.

## Limits

The constructed orders have no assigned probability. The buyer's rule is an explicit test assumption. No inference about the frequency of a fault is valid. In these examples the event order is complete, the signed correction and named reviewer are assumed genuine and the displayed amount is known. Missing, unordered or inconsistent evidence cannot support a pass. These assumptions require separate checks in a supplier demonstration. Record the software version and preserve the original records before interpreting the result.

The analysis and translations used AI assistance. No independent review.
