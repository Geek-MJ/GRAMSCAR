# Step 5 — new decision after the withdrawal of GPT-OSS-120B

[Official scenario](modified-case-en.md): each call sent to GPT-OSS-120B receives one HTTP 404 before an answer, with no usage and zero call cost. No new provider request is made. The other prices and all other traces stay unchanged. Fixed quorums retain their panel and threshold. The original TD2 routing rule invokes its next available eligible model after the simulated refusal.

The use case and cost assumptions remain identical to [decision.md](decision.md): a customer-facing revenue figure, USD 200 per wrong answer and USD 2 per abstention.

| Configuration | Correct / wrong / abstained (of 20) | Calls / refused | Calls USD/question | Error + abstention USD/question | Total USD/question |
|---|---|---|---:|---:|---:|
| 20B | 18 / 2 / 0 | 20 / 0 | 0.000198001 | 20 | 20.000198001 |
| 120B | 0 / 0 / 20 | 20 / 20 | 0 | 2 | 2 |
| Ling | 18 / 2 / 0 | 20 / 0 | N/A | 20 | N/A |
| TD2 2-of-3 | 10 / 0 / 10 | 62 / 22 | N/A | 1 | N/A |
| Day 2-of-3 | 16 / 0 / 4 | 60 / 20 | N/A | 0.4 | N/A |
| **TD2 routing** | **20 / 0 / 0** | **24 / 4** | **0.000348143** | **0** | **0.000348143** |
| TD2 3-of-5 | 11 / 1 / 8 | 102 / 22 | N/A | 10.8 | N/A |
| Proposed TD3 routing | 10 / 0 / 10 | 20 / 10 | 0.00007761 | 1 | 1.00007761 |

Sources: [new full table](part-b-configuration-modified.csv), [cost breakdown](decision-costs-modified.csv), [question-level outcomes](part-b-decisions-modified.csv), [fallback call audit](td2-routing-calls-modified.csv).

## What changed, line by line

- 20B and Ling: no call to the withdrawn model; no change in attempts, coverage, cost or outcomes.
- 120B: 20 refusals, no tokens, zero known API/spend cost, coverage undefined (0/0), all 20 questions abstain.
- TD2 2-of-3: 62 calls remain, refusals 2 → 22; coverage 40/60 → 20/40, known subtotal 0.02900333 → 0.02111040 USD; eight correct answers become abstentions.
- Day 2-of-3: 60 calls remain, refusals 0 → 20; coverage 40/60 → 20/40, known subtotal 0.01185295 → 0.00396002 USD; C02, C11, C18 and C19 now abstain, including the formerly wrong C19.
- TD2 routing: 20 → 24 attempts (four refused 120B calls followed by four Qwen calls); known-usage coverage remains 20/20. Calls with usage remain 20; input/output tokens 12,814/5,007 → 12,746/3,800; batch API equivalent 0.00498843 → 0.00696286 USD. All 20 returned values remain correct in this replay.
- Optional TD2 3-of-5: 102 calls remain, refusals 2 → 22; coverage 60/100 → 40/80, known subtotal 0.03296335 → 0.02507042 USD; six correct answers become abstentions.
- Optional proposed TD3 routing: 20 calls remain, 10 refusals, coverage 20/20 → 10/10; 10 age questions abstain. Batch API equivalent 0.00649280 → 0.00155220 USD.

The full price of quorums is still unavailable where exact model prices are missing. The known subtotals are not complete costs.

## Recommendation and impact

Our recommendation is unchanged: original TD2 family routing, now using Qwen for the four F2 cases, with deterministic SQL validation against the source for every customer-facing result (including Qwen). At the observed rates the withdrawal increases the measured total per question by:

0.000348143 − 0.0002494215 = **0.0000987215 USD per question** (0.00197443 USD per 20-question batch). No observed extra business loss in this replay.

The check's incremental cost and residual risk are not measured. The fallback's perfect performance is only an in-sample observation; validate on independent questions and abstain if verification fails.
