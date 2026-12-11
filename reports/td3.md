# TD3 — Quantifying and deciding

**ESILV · DIA2_3 (GRAMSCAR) · 11 December 2026**

## Objective

We compared the cost and reliability of answering SQL revenue questions with individual models, fixed quorums and the original TD2 routing rule. The use case is a customer-facing revenue figure. We reused the TD1 traces, the day-model replay and the dated prices, without making new API calls.

## Results and decision

| Configuration | Correct / wrong / abstained | Total estimated USD/question |
|---|---:|---:|
| GPT-OSS-20B | 18 / 2 / 0 | 20.000198001 |
| GPT-OSS-120B | 19 / 1 / 0 | 10.0003946465 |
| Original TD2 routing | 20 / 0 / 0 | 0.0002494215 |

The total combines API-equivalent calls, USD 200 per wrong answer and USD 2 per abstention. These are illustrative business costs, not measured company losses. The remaining configurations and unavailable price entries are documented in the [full table](../td3/part-b-configuration.csv) and [decision costs](../td3/decision-costs.csv).

We recommend the original TD2 routing rule with an independent deterministic SQL check before delivery. The earlier five-model quorum accepted an incorrect zero on C02; the new day quorum made the same type of error on C19. Agreement alone is insufficient for a customer-facing figure.

## Withdrawal scenario

When GPT-OSS-120B is withdrawn in the simulation, Qwen replaces it on four F2 questions. The routing rule retains 20/20 correct results. Its estimated cost rises to USD 0.000348143 per question, an increase of USD 0.0000987215. The [modified table](../td3/part-b-configuration-modified.csv) and [decision](../td3/modified-decision.md) record the effect on every configuration.

## Analysis and limitations

Pair C calculated a tipping point of USD 0.000514205 per incorrect answer against 20B alone. The Wilson 95% wrong-answer interval for routing is 0–16.1%. At the upper bound, the stressed cost is approximately USD 32.23 per question, higher than the observed costs of 20B and 120B. The recommendation is therefore conditional, not a statistically established production winner.

The questions are designed, correlated and drawn from the same batch used to develop the routing policy. The day model is replayed and the outage is simulated. Actual Groq spend, live quota availability, verification cost and performance are unmeasured. Production use requires independent validation on new questions and abstention when a result cannot be verified.

## Contributions and evidence

| Pair | Contribution |
|---|---|
| A | [Cost calculation](../td3/compute_part_a.py), dated prices and modified case costs |
| B | [Outcome replay](../td3/compute_part_b.py), decision, modified decision and three slides |
| C | [Tipping point](../td3/Analyse_Pair_C/tipping-point.md), [uncertainty](../td3/Analyse_Pair_C/uncertainty.md) and [final conclusion](../td3/Analyse_Pair_C/limits_conclusion.md) |

AI assistance supported code, calculations and documentation. The source traces were retained. Maurine recorded the human Pair B cross-review in [review-B.md](../td3/review-B.md); the [A](../td3/review-A.md) and [C](../td3/review-C.md) files record automated checks rather than human sign-offs. Individual contribution assignments beyond the recorded evidence are not specified.

The [TD3 README](../td3/README.md) lists the reproduction commands. Independent automated checks cover all 320 configuration-question decisions across the two scenarios. The [presentation](../td3/slides.pptx) and [figure evidence](../td3/slide3-sources.md) are included in the repository.
