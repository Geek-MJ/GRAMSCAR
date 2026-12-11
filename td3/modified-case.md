# TD3 — Modified case: Pair A calculations

The scenario withdraws GPT-OSS-120B. Each question sent to this model now produces one HTTP 404 before any answer. The attempt is counted as a refusal, with zero cost and no tokens. The original prices are used for the other models. The simulated calls are marked `scenario_override=True` in the audit. [Scenario statement](modified-case-en.md) · [Modified call audit](call-costs-modified.csv)

| Configuration | Calls | Refused | Coverage | Input / output tokens | API equivalent (USD) | Known subtotal (USD) | Correct / wrong / abstained |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| GPT-OSS-20B | 20 | 0 | 20/20 | 12,814 / 4,949 | 0.00396002 | — | 18 / 2 / 0 |
| GPT-OSS-120B | 20 | 20 | N/A (0/0) | 0 / 0 | 0 | — | 0 / 0 / 20 |
| Day model | 20 | 0 | 0/20 | 12,958 / 2,527 | N/A | 0 | 18 / 2 / 0 |
| TD2 quorum 2 of 3 | 62 | 22 | 20/40 | 23,792 / 5,643 | N/A | 0.02111040 | 10 / 0 / 10 |
| Day quorum 2 of 3 | 60 | 20 | 20/40 | 25,772 / 7,476 | N/A | 0.00396002 | 16 / 0 / 4 |
| Proposed TD3 routing | 20 | 10 | 10/10 | 6,384 / 1,297 | 0.00155220 | — | 10 / 0 / 10 |
| TD2 quorum 3 of 5 (optional) | 102 | 22 | 40/80 | 48,464 / 14,000 | N/A | 0.02507042 | 11 / 1 / 8 |

The full table contains both cost columns, the API equivalent per question, the sources and the dates. [Modified table](modified-case-table.csv) · [Baseline table](configuration-comparison-en.csv) · [Numeric differences](modified-case-differences.csv)

| Configuration | Effect of the withdrawal |
| --- | --- |
| GPT-OSS-20B | All 20 calls go to GPT-OSS-20B. |
| GPT-OSS-120B | All 20 calls are refused. Usage drops to zero, so coverage is undefined. The API equivalent and spend in the scenario are zero. All 20 questions abstain. |
| Day model | All 20 calls use the OpenRouter replay. |
| TD2 quorum 2 of 3 | The 20 new 404s add to the two Qwen 429s. Cohere and Qwen must agree to reach two votes. Eight correct answers become abstentions. |
| Day quorum 2 of 3 | The 20 calls to 120B are refused. GPT-OSS-20B and the day model must agree to reach two votes. C02, C11, C18 and C19 now abstain. C19 was an accepted wrong result in the baseline. |
| Proposed TD3 routing | The 10 age questions sent to 120B each produce one 404 and one abstention. There is no fallback in the proposed rule. The API equivalent per question falls from 0.00032464 to 0.00007761 USD. This difference covers API calls only. |
| TD2 quorum 3 of 5 | The 20 new 404s add to the two Qwen 429s. Three of the four remaining models must agree, so six correct answers become abstentions. |

The quorums retain their panel sizes and thresholds. The known subtotals fall by 0.00789293 USD in each quorum because the 120B calls become refusals. Each panel still contains at least one model without a documented exact paid price, so its full API equivalent remains `N/A`. [Modified decisions by question](question-decisions-modified.csv)

These are the cost and outcome inputs for the Pair B decision. To measure the effect on the chosen use case, compare its total cost per question before and after the withdrawal, including the agreed costs of a wrong answer and of an abstention.

## Integrated Pair B decision

The original TD2 rule is evaluated as required by the assignment in addition to the proposed age/non-age routing above. The full corrected table, with all six required configurations, is [part-b-configuration-modified.csv](part-b-configuration-modified.csv). The unchanged use case is a customer-facing revenue figure, with the lecture's illustrative USD 200/error and USD 2/abstention.

The original TD2 routing selects Qwen on the four affected F2 cases after a simulated refusal, preserving 20 correct of 20, zero wrong and zero abstentions. Its measured total API-equivalent cost rises from USD 0.0002494215 to USD 0.000348143 per question. The difference is USD 0.0000987215 per question. It remains the conditional recommendation, with deterministic source SQL verification required before delivery, including on fallback. Additional verification cost and performance are unmeasured.

See [modified-decision.md](modified-decision.md) for all eight lines, the new total-cost table, per-line changes, and limitations. Evidence: [modified decision costs](decision-costs-modified.csv), [call audit](td2-routing-calls-modified.csv).
