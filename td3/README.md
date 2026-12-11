# TD3 — Part A: configuration costs

This analysis compares six configurations on the same 20 questions, C01–C20. It also includes the optional TD2 3-of-5 quorum. The routing row uses a new policy proposed for TD3 because the group had the kit example with synthetic resources and had yet to adapt it to the real models.

From the root of the repository or the extracted archive, run:

```bash
python3 td3/compute_part_a.py
python3 td3/verify_part_a.py
```

The scripts use Python 3.10+ and the standard library. The inputs are included and the calculation runs offline.

| File | Content |
| --- | --- |
| [configuration-comparison-en.csv](configuration-comparison-en.csv) | Baseline configuration table with the dated prices of the day |
| [modified-case-table.csv](modified-case-table.csv) | Recomputed table after the simulated withdrawal of GPT-OSS-120B |
| [modified-case.md](modified-case.md) | Explanation of how the withdrawal changes each configuration |
| [day-prices.csv](day-prices.csv) | Original price inputs, including price dates, sources and older kit prices |
| [traces-td1.csv](traces-td1.csv) and [traces-day-model.csv](traces-day-model.csv) | 102 recorded TD1 attempts and 20 replayed attempts |
| [call-costs.csv](call-costs.csv) and [call-costs-modified.csv](call-costs-modified.csv) | Tokens, exact prices, cost and physical source lines for each call in each configuration |
| [question-decisions.csv](question-decisions.csv) and [question-decisions-modified.csv](question-decisions-modified.csv) | Case-by-case results, ballots and trace references for Pair B |
| [routing-rule-proposed.md](routing-rule-proposed.md) | New TD3 routing policy, case groups and handling of unavailable models |
| [evidence/input-sha256.json](evidence/input-sha256.json) | Checksums of the inputs used to build the tables |

## Calculation by hand

For **C11**, GPT-OSS-120B received **632 input tokens** and returned **418 output tokens**. C11 asks for the revenue from all orders of customers who are exactly 25 on 2026-12-01. The trace is the first record of [traces-td1.csv](traces-td1.csv#L2-L7) (`groq:openai/gpt-oss-120b:C11`).

The Groq Developer prices dated **2026-12-02** are **0.33 USD per million input tokens** and **0.71 USD per million output tokens**, as recorded in [day-prices.csv](day-prices.csv#L2). The provider source recorded in the pricing file is [Groq Models](https://console.groq.com/docs/models).

```text
Input component    632 × 0.33 = 208.56
Output component   418 × 0.71 = 296.78
API equivalent     (208.56 + 296.78) / 1,000,000 = 0.00050534 USD ex tax
```

The 315 reasoning tokens in the trace are included in the 418 output tokens. The native cost field is empty, so the actual spend for this call is `N/A`. The same calculation appears in [call-costs.csv](call-costs.csv) under `gpt_oss_120b`, `C11`.

## Baseline results

| Configuration | Calls | Refused | Coverage | Input / output tokens | API equivalent (USD) | Known subtotal (USD) | Actual spend (USD) | Correct / wrong / abstained |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| GPT-OSS-20B | 20 | 0 | 20/20 | 12,814 / 4,949 | 0.00396002 | — | N/A | 18 / 2 / 0 |
| GPT-OSS-120B | 20 | 0 | 20/20 | 12,814 / 5,161 | 0.00789293 | — | N/A | 19 / 1 / 0 |
| Day model | 20 | 0 | 0/20 | 12,958 / 2,527 | N/A | 0 | 0¹ | 18 / 2 / 0 |
| TD2 quorum 2 of 3 | 62 | 2 | 40/60 | 36,606 / 10,804 | N/A | 0.02900333 | N/A | 18 / 0 / 2 |
| Day quorum 2 of 3 | 60 | 0 | 40/60 | 38,586 / 12,637 | N/A | 0.01185295 | N/A | 19 / 1 / 0 |
| Proposed TD3 routing | 20 | 0 | 20/20 | 12,814 / 5,267 | 0.00649280 | — | N/A | 19 / 1 / 0 |
| TD2 quorum 3 of 5 (optional) | 102 | 2 | 60/100 | 61,278 / 19,161 | N/A | 0.03296335 | N/A | 17 / 1 / 2 |

¹ The original day-model run recorded `cost_native=0` in all 20 replay records. Its token usage belongs to that earlier run.

The TD2 quorum has two Qwen attempts refused with HTTP 429 on C19 and C20. Both records have zero cost and no token counters. Each successful retry appears on its own row. The attempt field records the attempt number, so counting rows yields 62 calls rather than summing the sequence numbers. See [C19 trace](traces-td1.csv#L760) and [C20 trace](traces-td1.csv#L775).

Coverage divides calls with a documented exact price by calls with known usage. The day model has zero priced calls out of 20 with known usage. Its known subtotal is zero because the priced set is empty. The total is `N/A`. A configuration with incomplete pricing keeps its known subtotal and its coverage. Known API totals are divided by all 20 questions to obtain the API equivalent per question.

For successful Groq calls, the supplied traces leave `cost_native` blank and the inputs contain no dated evidence of the free plan used for those runs. Their actual spend remains `N/A`. OpenRouter native cost values come directly from the trace. The CSV and JSONL copies of the day model are checked against each other and counted once.

For outcomes, the latest attempt of each model supplies its value. The quorum uses the TD2 `vote_k_sur_n` method with a fixed panel and threshold. The method is extracted into [vote_td2.py](vote_td2.py) for offline reproduction. The reference is compared after voting. The reference values agree across the supplied traces and the calculation uses those values. An independent database run and a human cross-review are separate validation steps. The observed frequencies describe this batch of 20 questions.

## Integrated TD3 — Part B and working analysis

The repository uses the professor's required lowercase `td3/` directory. The supplied Part A table and original archive remain intact in substance; the source paths were corrected to match the required directory, and the expected evidence folder was restored.

From the repository root, using Python 3.10+ and the standard library:

```bash
python3 td3/compute_part_a.py
python3 td3/verify_part_a.py
python3 td3/compute_part_b.py
python3 td3/verify_part_b.py
```

The first two commands reproduce the existing Part A tables, and the last two produce and independently verify the integrated configuration and decision tables. No API credentials, new model requests or external data downloads are required. The original TD2 family routing is the required line 6; the new proposal remains as an optional extra for comparison.

| Deliverable | File |
|---|---|
| Integrated baseline (six required configurations and two optional rows) | [part-b-configuration.csv](part-b-configuration.csv) |
| Baseline decisions with ballots | [part-b-decisions.csv](part-b-decisions.csv) |
| Six-model question matrix | [model-question-matrix.csv](model-question-matrix.csv) |
| TD2 routing replay and call evidence | [routing-replay.md](routing-replay.md), [td2-routing-calls.csv](td2-routing-calls.csv) |
| Business decision and loss-adjusted costs | [decision.md](decision.md), [decision-costs.csv](decision-costs.csv) |
| Working tipping point, interval, and limitations | [analysis.md](analysis.md), [decision-metrics.json](decision-metrics.json) |
| Modified case | [modified-case.md](modified-case.md), [modified-decision.md](modified-decision.md), [part-b-configuration-modified.csv](part-b-configuration-modified.csv), [decision-costs-modified.csv](decision-costs-modified.csv) |
| Three slides and evidence links | [slides.pptx](slides.pptx), [slide3-sources.md](slide3-sources.md) |
| Cross-review evidence (Pair B human review received; A/C confirmation pending) | [review-A.md](review-A.md), [review-B.md](review-B.md), [review-C.md](review-C.md) |
| Session report | [reports/td3.md](../reports/td3.md) |

Optional slide regeneration: `uv run --no-project --with python-pptx python td3/build_slides.py` (or install python-pptx in your own virtual environment). The PPTX is already included.

The evidence files document the observations and assumptions. Pair B human review has been received; remaining cross-pair reviews, contribution names, the oral, and Moodle submission must be completed by the team. No reviewer identity or sign-off has been invented.
