# Does mentioning both amounts mean the assistant warned the buyer?

Ahmadreza Samadi · 29 December 2026 · Analysis plan for an exploratory replay

A buyer is considering a quick regression check for invoice disputes. A reply passes if it contains both dollar strings in the answer key. The buying team wants an explicit warning that the records conflict and that the decision needs resolution. Can they use the text check as a substitute?

The earlier study and some individual replies were already known when I chose this question. I fixed the following rules locally before counting the matches. This is a follow-up on existing data, without outside registration or human validation.

1. Use every public case marked as a conflict whose answer key ends in two dollar amounts joined by the exact text “ or ” followed by a full stop. Include calculated totals. Keep the dollar signs and commas. Use the final pair only.
2. Keep the first recorded response from each of three models for the ordinary request, the extra sentence and the three-step request. Keep all eligible responses. Each case contributes nine rows that share the same records.
3. Run Promptfoo’s built-in `contains-all` assertion on the two literal strings. Require no particular order or word boundary. Check the same rule with Python substring tests. A formatting change can affect this rule.
4. Compare with the saved final grade `WARN`. The reference grades came from AI-assisted scoring and later consistency checks. Count both kinds of disagreement. Report passes with no clear warning by the saved code and clear warnings missed by the string rule. Give counts for each request and overall. Identify how many distinct cases each count covers.
5. For a practical counterexample show a passing response without a clear warning and a failing response with a clear warning if either exists. Select the first in case ID, request order and model order. Show the recorded replies unchanged alongside the source task and grade.

The cases are fictional English tasks. This comparison examines how one assertion behaves on existing replies. It cannot evaluate false alarms on agreeing records, establish that a grade is correct, estimate real error rates, or measure whether a payment system would actually stop. No new model calls.
