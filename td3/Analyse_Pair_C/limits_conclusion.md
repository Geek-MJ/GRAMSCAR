# Person 3 — Limits and final conclusion

**Use case:** a revenue figure shown to a customer.
**Business assumptions (Lecture 3, illustrative):** a wrong answer costs **USD 200**, an abstention costs **USD 2**.
**Data:** one fixed batch of 20 questions (C01–C20), prices dated 2026-12-02.

This part uses the results of Person 1 (`tipping-point.md`) and Person 2 (`uncertainty.md`), and Pair A and B's figures in `td3/part-b-configuration.csv` and `td3/decision.md`.

## 1. Limits

1. **The 20 questions are not independent.** The course designed them on one database, and many repeat the same traps (age at a date, period filters, product lists). One mistake pattern can hit several questions at once. The Wilson interval assumes independent questions, so it is a teaching calculation, not a guarantee.

2. **Test questions are not real user questions.** Real customers ask new, unclear and sometimes wrong questions, in other words and about other tables. Our 20 questions are clean and known in advance. Results on this test bench do not transfer directly to real traffic.

3. **20 questions give no general error rate and no permanent ranking.** "0 wrong out of 20" does not mean "0 % errors": with 95 % confidence, the real error rate of routing could be up to **16.1 %** (Person 2). One batch does not rank the models for good.

4. **The routing rule was built on the same data.** The TD2 families were chosen from these TD1 results, so 20 of 20 is an in-sample, optimistic score.

5. **Reference values exist only on this test bench.** We know the right answer because the course gives a reference SQL result. In production there is no answer key, so an independent check is needed: deterministic SQL against the source, or human review of a sample.

6. **A quorum does not guarantee a correct answer.** Different models can make the same mistake, and then the majority is wrong. A quorum gives no guaranteed error bound.
   - **C02**, old 3-of-5 panel: 20B, Cohere and Dots all returned **0** instead of **590,320** cents, and the vote accepted 0.
   - **C19**, day 2-of-3 panel: 120B and Ling both returned **0** instead of **1,990** cents, and outvoted 20B, which was right.

   Agreement shows that models give the same number, not that the number is true.

7. **Replayed and simulated data, unmeasured costs.** The day model (Ling) lines are a replay of an earlier run, and no new API calls were made. The 120B withdrawal is simulated. We did not measure quotas, latency, real Groq spend, or the cost and accuracy of the SQL check. Missing paid prices stay N/A, not zero.

## 2. Final conclusion (integration of Pairs A, B and C)

| Source | Result |
|---|---|
| Pair A (costs) | TD2 routing costs **USD 0.0002494215** per question in calls. Only 20B alone is cheaper in calls (USD 0.000198001). |
| Pair B (outcomes) | Routing: **20 correct, 0 wrong, 0 no answer** out of 20. Total cost per question: routing 0.0002494215, 120B 10.0003946465, 20B 20.000198001 USD. |
| Person 1 (tipping point) | Routing beats 20B as soon as an error costs more than **USD 0.000514205**. Our use case (USD 200) is far above, so routing wins. |
| Person 2 (uncertainty) | Routing's wrong-answer rate: 0 of 20, 95 % interval **0 %–16.1 %**. At the upper bound, routing costs **USD 32.23** per question, more than 20B and 120B at their observed rates. The recommendation is not robust. |
| Person 3 (limits) | The batch is small, designed, not independent and in-sample. The answer key exists only on the test bench, and a quorum can be wrong. |

**Recommendation:** use the **original TD2 routing rule with a deterministic SQL check before delivery**, including on the fallback model. If the check fails or the question is outside the known families, abstain and ask for manual verification.

This is a **conditional** recommendation based on one batch of 20 questions, not a proven winner. Before production, test the rule on new, representative questions and monitor a verified sample of customer figures every week.