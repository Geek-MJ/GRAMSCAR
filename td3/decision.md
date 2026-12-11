# TD3 — Pair B: outcomes and business decision

**Use case:** an assistant producing a revenue figure shown to a customer. We use the illustrative business assumptions in [Lecture 3, sections 30–34](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/lectures/cm3-en.html): an incorrect answer costs **USD 200** (correction, follow-up, customer impact) and an abstention costs **USD 2** (manual answer or delay). These are teaching assumptions, not measured company losses. All API equivalents are USD excluding tax.

## Data and method

We use the original 102 TD1 trace records (100 distinct cells plus two Qwen HTTP 429 retries), the 20 replay records for Ling 3.0 Flash Santé, and the 20 independent reference values in [reference-td1.csv](../td1/reference-td1.csv). The CSV/JSONL copies of the day data are not double-counted. The latest attempt of each model supplies one integer value or no value. A quorum retains its fixed panel and strict majority; the reference is consulted only after voting.

The supplied TD2 voting function is used, not rewritten. Its executable AST matches the extracted function in [vote_td2.py](vote_td2.py). For line 6, we call the actual TD2 `choose()` and `load_models()` functions in [atelier-routage-person3.py](../td2/C-routing/atelier-routage-person3.py) with an explicit available-quota assumption. This corrects the distinction between the existing family rule and Part A's optional new age/non-age proposal; both rows are retained, and Part A's figures are preserved. See [routing-replay.md](routing-replay.md).

## Outcomes

| Configuration | Correct of 20 | Wrong of 20 | No answer of 20 |
|---|---:|---:|---:|
| GPT-OSS-20B | 18 | 2 | 0 |
| GPT-OSS-120B | 19 | 1 | 0 |
| Day model (Ling, replay) | 18 | 2 | 0 |
| TD2 2-of-3 | 18 | 0 | 2 |
| Day 2-of-3 | 19 | 1 | 0 |
| **Original TD2 routing** | **20** | **0** | **0** |
| Optional TD2 3-of-5 | 17 | 1 | 2 |
| Optional proposed TD3 routing | 19 | 1 | 0 |

All frequencies are out of the same twenty questions. Evidence: [full table](part-b-configuration.csv), [question-level outcomes and ballots](part-b-decisions.csv), [six-model matrix](model-question-matrix.csv).

### Why a quorum is not proof

For C02, the old 3-of-5 panel accepted 0 cents (three models agreed) instead of 590,320 cents. The fixed TD2 2-of-3 correctly returned 590,320. The day model also returns 590,320, so the new 2-of-3 gets C02 right.

But on C19 the new 2-of-3 returns **0**: GPT-OSS-120B and Ling agree on zero while 20B returns the correct 1,990 cents. A deterministic SQL check of the actual age window, product and order dates would catch the discrepancy; matching numbers alone do not prove correctness. In the day model, C18 uses a birthday equality instead of completed age at the order date; C19 uses an equality against a single birth date instead of the full 25-year-old birth-date interval. The fixed panel abstains on C17 and C19. See the traces for the precise SQL and the reference file for the independent query.

## Total cost per question

Formula: API-equivalent calls per question + (wrong / 20) × USD 200 + (abstentions / 20) × USD 2.

| Configuration | Calls / question | Wrong cost | Abstention cost | Total USD / question |
|---|---:|---:|---:|---:|
| 20B | 0.000198001 | 20 | 0 | 20.000198001 |
| 120B | 0.0003946465 | 10 | 0 | 10.0003946465 |
| Ling | N/A | 20 | 0 | N/A |
| TD2 2-of-3 | N/A | 0 | 0.2 | N/A |
| Day 2-of-3 | N/A | 10 | 0 | N/A |
| **TD2 routing** | **0.0002494215** | **0** | **0** | **0.0002494215** |
| TD2 3-of-5 | N/A | 10 | 0.2 | N/A |
| Proposed TD3 routing | 0.00032464 | 10 | 0 | 10.00032464 |

For example, 20B costs 0.000198001 + (2/20 × 200) = 20.000198001 USD per question. 120B costs 0.0003946465 + (1/20 × 200) = 10.0003946465. TD2 routing costs 0.00498843 / 20 + 0 + 0. See [decision-costs.csv](decision-costs.csv) and [call-level routing costs](td2-routing-calls.csv).

N/A is not zero. The unpriced configurations' error and abstention components are still shown. The day model's recorded native spend was zero for its original run, not consumption today; successful Groq calls have no native spend proof in the cost evidence, so actual spend is N/A. These columns are kept separate in the configuration table.

## Recommendation

We recommend the existing TD2 family routing **with a deterministic SQL check against the source before delivery**, including on the fallback. Under the replay assumptions it achieved 20 correct, 0 wrong and 0 abstentions, and the lowest known total. Even the unknown-price configurations have nonnegative call costs and observed business-loss components above its measured call cost. The recommendation is **conditional on the independent check being implementable and affordable**: the check's compute/human cost, detection performance and residual errors were not measured here. An integer-format check is not sufficient. For an unknown question or failed check, abstain and request manual verification.

The routing rule was developed on the same TD1 batch; the perfect result is retrospective, not an independent test and not a guarantee. A conservative sensitivity test in [analysis.md](analysis.md) explains why we cannot claim the ordering persists under uncertainty. For real deployment, test a new sample and monitor verified customer-facing results weekly.
