# TD3 — Quantifying and deciding

**Session:** 11 December 2026 · DIA2_3 (GRAMSCAR)

We evaluated the original five TD1 models and Ling 3.0 Flash Santé on the same 20 questions. The comparison combines dated API prices, recorded outcomes and the cost of wrong answers or abstentions. It includes the simulated withdrawal of GPT-OSS-120B.

## Results

| Configuration | Correct / 20 | Wrong / 20 | Abstained / 20 |
|---|---:|---:|---:|
| GPT-OSS-20B | 18 | 2 | 0 |
| GPT-OSS-120B | 19 | 1 | 0 |
| Ling (replay) | 18 | 2 | 0 |
| TD2 2-of-3 quorum | 18 | 0 | 2 |
| Day 2-of-3 quorum | 19 | 1 | 0 |
| Original TD2 routing | 20 | 0 | 0 |
| TD2 3-of-5 (optional) | 17 | 1 | 2 |
| Proposed TD3 routing (optional) | 19 | 1 | 0 |

For a revenue figure shown to a customer, we selected the original TD2 routing rule with independent SQL verification. Its estimated API-equivalent cost per question is USD 0.0002494215 in the baseline and USD 0.000348143 after withdrawal. Both scenarios returned 20 correct answers in this replay. The Wilson wrong-answer interval is 0–16.1%; the result does not guarantee future accuracy.

## Deliverables

| Pair | Code and evidence |
|---|---|
| A — Costs | [Code](compute_part_a.py), [cost table](configuration-comparison-en.csv), [call audit](call-costs.csv), [modified table](modified-case-table.csv) |
| B — Outcomes and decision | [Code](compute_part_b.py), [integrated results](part-b-configuration.csv), [ballots](part-b-decisions.csv), [model matrix](model-question-matrix.csv), [decision](decision.md), [total costs](decision-costs.csv), [routing audit](td2-routing-calls.csv) |
| C — Analysis | [Summary](analysis.md), [tipping point](Analyse_Pair_C/tipping-point.md), [uncertainty](Analyse_Pair_C/uncertainty.md), [limits and conclusion](Analyse_Pair_C/limits_conclusion.md), [interval code](compute_uncertainty.py), [interval results](uncertainty-intervals.csv) |
| Modified case | [Scenario](modified-case-en.md), [cost explanation](modified-case.md), [updated decision](modified-decision.md), [integrated results](part-b-configuration-modified.csv), [total costs](decision-costs-modified.csv), [fallback audit](td2-routing-calls-modified.csv) |
| Presentation | [Final oral presentation — Parts A, B and C](slides.pptx), [figure evidence](slide3-sources.md) |
| Cross-reviews | [A](review-A.md), [B](review-B.md), [C](review-C.md) |
| Report | [TD3 session report](../reports/td3.md) |

The integrated table contains the required original TD2 routing rule and retains the proposed age/non-age routing policy as an additional comparison. The original Pair A calculations are retained separately.

## Reproduction

From the repository root with Python 3.10+:

```bash
python3 td3/compute_part_a.py
python3 td3/verify_part_a.py
python3 td3/compute_part_b.py
python3 td3/verify_part_b.py
python3 td3/compute_uncertainty.py
python3 td3/verify_structure.py
```

No new API requests are made. Inputs are [dated prices](day-prices.csv), [TD1 traces](traces-td1.csv), [day-model traces](traces-day-model.csv) and [input checksums](evidence/input-sha256.json). The original 102 TD1 attempts and 20 Ling replay records describe the same 20 questions. We count retries as calls, not as additional ballots.

## Calculation by hand

For **C11**, GPT-OSS-120B received **632 input tokens** and returned **418 output tokens**. C11 asks for the revenue from all orders of customers who are exactly 25 on 2026-12-01. The trace is the first record of [traces-td1.csv](traces-td1.csv#L2-L7) (`groq:openai/gpt-oss-120b:C11`).

The Groq Developer prices dated **2026-12-02** are **0.33 USD per million input tokens** and **0.71 USD per million output tokens**, as recorded in [day-prices.csv](day-prices.csv#L2). The provider source recorded in the pricing file is [Groq Models](https://console.groq.com/docs/models).

```text
Input component    632 × 0.33 = 208.56
Output component   418 × 0.71 = 296.78
API equivalent     (208.56 + 296.78) / 1,000,000 = 0.00050534 USD ex tax
```

The 315 reasoning tokens in the trace are included in the 418 output tokens. The native cost field is empty, so the actual spend for this call is `N/A`. The same calculation appears in [call-costs.csv](call-costs.csv) under `gpt_oss_120b`, `C11`.

## Reading the cost estimates

API-equivalent cost uses the documented input and output prices for the exact provider/model route. Pricing coverage is the share of calls with known usage that also have a documented price. Missing prices and unverified native spend are N/A, not zero. The known subtotal is not a full cost when pricing is incomplete. Refused calls without usage have zero cost. The Ling native cost is recorded as zero for the earlier replayed run.

The recommendation assumes USD 200 per incorrect answer and USD 2 per abstention, using the lecture's illustrative business assumptions. The independent SQL check is a deployment requirement; its cost and effectiveness were not measured.

The review records distinguish human review from automated checks. Pair B's human review is recorded; Pair A and Pair C human cross-review sign-offs and the cross-pair slide-link check are not recorded in the current repository.

The final oral presentation is the team-supplied three-slide deck. The earlier `build_slides.py` generates a different analytical layout; it is not needed to reproduce the final team deck. See the figure evidence for clarification of the original Pair A slide labels.
