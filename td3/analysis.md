# TD3 — Quantitative analysis

## Tipping point

Compare 20B alone and the original TD2 routing rule for the customer-facing figure. Let E be the cost of a wrong answer in USD, holding abstention cost at USD 2. Both configurations have zero abstentions in this batch.

20B: 0.000198001 + (2/20) × E.

Routing: 0.0002494215 + (0/20) × E.

Equating gives E = (0.0002494215 − 0.000198001)/(2/20) = **0.000514205 USD per error**. Below that, 20B is cheaper; above, routing is cheaper using observed results and API-equivalent calls only. Our illustrative USD 200 error cost is above the threshold. Neither option may deliver a customer-facing answer without the required independent check. Its incremental cost is excluded from both sides; a different check cost changes the tipping point.

## Uncertainty

The observed wrong-answer frequency for routing is 0 of 20 (0%). The Wilson 95% interval with n = 20 and z = 1.96 is **0%–16.1130%**, not proof of zero production risk. At the upper bound, the error component is 0.1611301255 × 200 = **32.22602510 USD/question**; adding the measured call cost gives **32.22627452 USD/question**, with observed abstention frequency held at zero.

Under this deliberately asymmetric stress (routing at its upper bound, alternatives held at observed frequencies), routing no longer beats the observed 20B total (20.000198001) or the observed 120B total (10.0003946465). This is a sensitivity test, not a formal paired comparison. All rates have uncertainty, and the batch is not random or independent, so the interval is a descriptive teaching calculation rather than a valid deployment guarantee. We retain routing as the conditional recommendation from the observed batch, not as a robust production winner. A new held-out evaluation and a deterministic check are required.

## Limits

- Twenty correlated, designed SQL questions are not independent samples of real traffic.
- The rule was selected using the same TD1 evidence; 20/20 is in-sample and optimistic.
- The reference SQL exists only on this test bench; production needs independent source validation and representative human-reviewed sampling.
- The day model is replayed; no new model calls were made; we did not measure route quotas, current latency, real Groq spend, or verification costs.
- The 120B withdrawal is a counterfactual, not a claim about actual provider availability.
- There is no permanent ranking or guaranteed error bound from a quorum. Missing exact paid prices are N/A.

Evidence: [computed metrics](decision-metrics.json), [cost table](decision-costs.csv), [calculation](compute_part_b.py). Reproduce from repository root with `python3 td3/compute_part_a.py && python3 td3/compute_part_b.py`.

Pair C's detailed results are recorded in [tipping point](Analyse_Pair_C/tipping-point.md), [uncertainty](Analyse_Pair_C/uncertainty.md) and [limits and conclusion](Analyse_Pair_C/limits_conclusion.md).
