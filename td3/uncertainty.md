# Person 2 — Uncertainty

## Question and conclusion

Does our original recommendation still hold when we account for uncertainty?

**Keep TD2 routing with an independent deterministic SQL check as a conditional
recommendation. Do not claim that routing is a proven winner or has zero risk.**
It gave the best observed result, but twenty questions are too few to establish
its performance on new questions. The check is required by the recommendation;
its effectiveness and extra cost have not been measured in this project.

## Method and definitions

We use the two-sided **Wilson score 95% confidence interval**, without continuity
correction, with **z = 1.96**, matching the existing TD3 analysis. The formula is
described by [NIST](https://itl.nist.gov/div898/handbook/prc/section2/prc241.htm)
and [UK public health statistical guidance](https://fingertips.phe.org.uk/static-reports/public-health-technical-guidance/Basic_statistics/Proportions.html).

For x correct answers out of n submitted questions, let p_hat = x/n:

```text
d = 1 + z^2/n
centre = (p_hat + z^2/(2n)) / d
half_width = z * sqrt(p_hat*(1-p_hat)/n + z^2/(4n^2)) / d
Wilson interval = [centre - half_width, centre + half_width]
```

Here **n = 20 questions for every configuration**. Accuracy means correct answers
divided by all submitted questions. An abstention is not a correct answer, but
it is also not a wrong answer. We do not use accuracy among answered questions:
that would hide the effect of abstention. For example, the TD2 2-of-3 panel has
18 correct answers and two abstentions: its accuracy here is 18/20 = 90%, even
though every answer it returned was correct.

API retries and the number of models in a quorum do not increase n. The 102
original trace records and the 20 day-model replay records still describe the
same twenty questions. The modified case is a simulation on those same questions,
not twenty additional independent observations.

## Baseline: accuracy intervals for every configuration

Counts come from [part-b-configuration.csv](part-b-configuration.csv).
The first six rows are the required configurations; the last two are optional
comparisons retained in the repository.

| Configuration | Correct | Wrong | Abstained | Accuracy | Wilson 95% interval |
|---|---:|---:|---:|---:|---:|
| GPT-OSS-20B | 18 | 2 | 0 | 90% | 69.90%–97.21% |
| GPT-OSS-120B | 19 | 1 | 0 | 95% | 76.39%–99.11% |
| Day model: Ling (replay) | 18 | 2 | 0 | 90% | 69.90%–97.21% |
| TD2 quorum 2-of-3 | 18 | 0 | 2 | 90% | 69.90%–97.21% |
| Day quorum 2-of-3 | 19 | 1 | 0 | 95% | 76.39%–99.11% |
| **Original TD2 routing** | **20** | **0** | **0** | **100%** | **83.89%–100.00%** |
| Optional TD2 quorum 3-of-5 | 17 | 1 | 2 | 85% | 63.96%–94.76% |
| Optional proposed TD3 routing | 19 | 1 | 0 | 95% | 76.39%–99.11% |

The original TD2 family routing and the proposed TD3 age/non-age routing are
different policies. The recommendation concerns the original TD2 rule.

## Worked example: routing, 20 correct answers out of 20

```text
x = 20; n = 20; p_hat = 1; z^2 = 3.8416
d = 1 + 3.8416/20 = 1.19208
centre = (1 + 3.8416/40) / 1.19208 = 0.9194349373
half_width = 1.96 * sqrt(3.8416/1600) / 1.19208 = 0.0805650627
accuracy interval = [0.8388698745, 1.0000000000]
                  = [83.89%, 100.00%]
```

For zero wrong answers out of twenty, the Wilson interval for the wrong-answer
rate is **0%–16.11%**. Zero observed errors therefore does not establish zero
future risk. For routing only, accuracy and the wrong-answer rate are complements
because there were no abstentions. In general, 1 - accuracy includes both wrong
answers and abstentions; it must not be used as the wrong-answer rate.

## Does uncertainty change the recommendation?

Routing has the highest observed accuracy. However, its interval overlaps those
of all the other baseline configurations. These are separate intervals for each
configuration, not an interval for their difference. Overlap alone is neither a
formal test of equal performance nor proof that routing is better. The same
questions were used for every configuration, so a formal comparison would need
to account for paired outcomes.

The existing business assumptions are USD 200 per wrong answer and USD 2 per
abstention. Using observed frequencies, the API-equivalent total cost per
question is:

| Configuration | Calls + observed error/abstention losses (USD/question) |
|---|---:|
| GPT-OSS-20B | 20.000198001 |
| GPT-OSS-120B | 10.0003946465 |
| Original TD2 routing | 0.0002494215 |

As a sensitivity check, substitute routing's upper Wilson wrong-answer rate
while keeping its observed abstention rate at zero:

```text
routing upper wrong-answer rate = 3.8416 / (20 + 3.8416)
                                = 0.1611301255
stressed cost = 0.0002494215 + 200 * 0.16113012549493322
              = 32.22627452 USD/question
```

At this stressed rate, routing is more expensive than 20B and 120B at their
observed rates. **Our cost ranking is therefore not robust to this sensitivity
check.** This is an asymmetric scenario: the alternatives also have uncertainty,
but their rates are held at observed values here. It is not a 95% confidence
interval for the total cost, and it does not prove that an alternative is better.
Prices, business-loss assumptions and verification costs also have uncertainty
that this calculation does not quantify. Actual provider spend remains separate
from API-equivalent cost.

**Decision:** retain routing plus independent SQL verification for further
evaluation, with abstention when verification cannot be established. Validate
the policy on new, representative questions before relying on its apparent
advantage. We cannot confirm a statistically established production winner from
this batch. This conclusion agrees with [analysis.md](analysis.md) and qualifies
the recommendation in [decision.md](decision.md).

## Modified case: GPT-OSS-120B withdrawal

For completeness, the same method applied to
[part-b-configuration-modified.csv](part-b-configuration-modified.csv) gives:

| Configuration | Correct | Wrong | Abstained | Accuracy | Wilson 95% interval |
|---|---:|---:|---:|---:|---:|
| GPT-OSS-20B | 18 | 2 | 0 | 90% | 69.90%–97.21% |
| GPT-OSS-120B | 0 | 0 | 20 | 0% | 0.00%–16.11% |
| Day model: Ling (replay) | 18 | 2 | 0 | 90% | 69.90%–97.21% |
| TD2 quorum 2-of-3 | 10 | 0 | 10 | 50% | 29.93%–70.07% |
| Day quorum 2-of-3 | 16 | 0 | 4 | 80% | 58.40%–91.93% |
| **Original TD2 routing, Qwen fallback** | **20** | **0** | **0** | **100%** | **83.89%–100.00%** |
| Optional TD2 quorum 3-of-5 | 11 | 1 | 8 | 55% | 34.21%–74.18% |
| Optional proposed TD3 routing | 10 | 0 | 10 | 50% | 29.93%–70.07% |

Routing keeps its 20/20 observed result, with the same uncertainty interval and
the same conditional recommendation. The existing cost estimate becomes
USD 0.000348143/question. The alternative model's successful values are replayed,
not newly measured under an outage. GPT-OSS-120B's 0/20 row is a mechanical
consequence of the simulated withdrawal; its Wilson upper limit must not be
read as a chance that a withdrawn model will answer successfully.

## Simple English explanation for the presentation

> Our routing rule answered all twenty questions correctly. But twenty questions
> are a small sample. Its Wilson 95% accuracy interval is about 84% to 100%, so
> we cannot assume that it will always be correct. Other configurations have
> wide intervals too, and these results do not establish a clear winner on new
> questions. If we use routing's upper error-rate limit in our cost calculation,
> its cost rises to about 32 dollars per question. That is a stress scenario,
> not a prediction. We keep routing with an independent SQL check as a
> conditional recommendation, and we need to test it on new questions.

## Limits and reproducibility

Wilson intervals use a binomial model with independent trials and a common
success probability. Our questions are designed, related, and not a random
sample of real traffic. The routing rule was developed using the same evidence.
These intervals are therefore descriptive teaching calculations, not validated
production guarantees. They describe question-level outcomes, not variability
across repeated generations of the same question. They are individual 95%
intervals, with no simultaneous-coverage claim across configurations or metrics.

Run from the repository root with Python 3.10+ and the standard library:

```bash
python td3/compute_uncertainty.py
```

The script reads the two existing configuration tables and writes
[uncertainty-intervals.csv](uncertainty-intervals.csv): sixteen rows, with full
precision to twelve decimal places for accuracy, wrong-answer and abstention
rate intervals. Report percentages above are rounded to two decimal places.
It makes no network or model calls and does not change the source tables.
The existing twenty-question counts are preserved; no human review is claimed.
