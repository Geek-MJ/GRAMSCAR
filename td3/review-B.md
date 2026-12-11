# Review B — Pair B recomputes the tipping point of Pair C

**Reviewer:** Maurine (Pair B), human cross-review of `td3/analysis.md` (working analysis prepared by MJ for Pair C; Pair C's own confirmation still pending).
**Recomputed from:** `td3/part-b-configuration.csv` (calls per question, wrong answers, abstentions) and the formula of the assignment, Step 3.

## What was recomputed

1. **Tipping point, GPT-OSS-20B alone vs TD2 routing rule** (number that moves: cost of an error E; abstention USD 2).
   - 20B: 0.000198001 + (2/20) × E + (0/20) × 2
   - Routing: 0.0002494215 + (0/20) × E + (0/20) × 2
   - Equal totals: E = (0.0002494215 − 0.000198001) / (2/20) = **0.000514205 USD per error**. ✅ Same value as in analysis.md.
2. **95 % Wilson interval for 0 wrong out of 20** (n = 20, z = 1.96): upper bound = 1.96² / (20 + 1.96²) = **0.1611 (16.1 %)**. ✅ Matches the assignment table (0 % to 16.1 %).
3. **Decision at the upper bound:** 0.1611301255 × 200 + 0.0002494215 = **32.2263 USD per question**. ✅ Same value as in analysis.md.

## Findings

- All three figures of analysis.md are correct.
- The tipping point is very low (about 0.0005 USD per error): as soon as an error costs more than a fraction of a cent, routing is cheaper than 20B alone. Our use case (USD 200 per error) is far above it, so the routing recommendation holds on the observed batch.
- Suggestion: a second tipping point against **GPT-OSS-120B alone** (the other single-model option) would be more informative, because 120B makes only 1 wrong answer out of 20.
- At the upper bound of the interval, routing (32.23 USD/question) is no longer cheaper than 20B or 120B at their observed rates: analysis.md states this clearly. The recommendation stays conditional on the deterministic check.

## Fixes

- No numerical fix needed.
- `analysis.md` says "it does not claim that a member of Pair C has reviewed it": Pair C must still review it and record its own confirmation; this Pair B review checks the figures only.


**Repository note:** Pair C subsequently added its independent analysis files in [Analyse_Pair_C](Analyse_Pair_C/). This review records Maurine's original findings; it does not establish an additional human sign-off.
