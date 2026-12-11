# TD3 — GRAMSCAR | Quantifying and deciding

**Session:** 11 December 2026. **Sub-group:** DIA2_3 (GRAMSCAR).

## Work and results

The project answers numeric business questions by generating SQL, executing it and checking the returned value. TD3 uses the TD1/TD2 traces and the professor's dated prices and additional model, without new API calls.

- Pair A's uploaded archive and calculation are preserved in [TD3](../td3/README.md). [Original costs](../td3/configuration-comparison-en.csv) include two updated prices, explicit missing price coverage and native-spend evidence.
- Pair B independently replayed the vote and compared against the repository reference file. It added [the six-model matrix](../td3/model-question-matrix.csv), [configuration table](../td3/part-b-configuration.csv) and [decision](../td3/decision.md).
- We applied the actual TD2 family routing rule instead of treating Pair A's new proposal as the required line 6. The original rule's available-capacity assumption is stated in [routing-replay.md](../td3/routing-replay.md); both original and proposed rows remain available.
- [Working analysis](../td3/analysis.md) includes the break-even point and uncertainty, for Pair C to confirm.
- The [modified case](../td3/modified-decision.md) replaces 120B calls with hypothetical 404s; the [new table](../td3/part-b-configuration-modified.csv) and fallback trace evidence are retained separately.
- [Slides](../td3/slides.pptx) and [slide 3 evidence map](../td3/slide3-sources.md) connect conclusions to original trace records and computations.

## Observations

The existing routing rule returns 20/20 correct answers on the original batch and on the simulated withdrawal with Qwen fallback. This is in-sample, retrospective evidence only. The day quorum accepts a wrong value on C19, and the old five-model quorum accepted a wrong value on C02. A majority is not truth. For the selected customer-facing revenue figure, the recommendation is routing with deterministic SQL verification, not routing without a check. Additional check cost and performance are unmeasured.

Baseline measured API-equivalent cost is USD 0.0002494215 per question, compared with USD 0.000348143 after withdrawal. The observed increment is USD 0.0000987215 per question. The 95% Wilson interval of 0/20 wrong answers is 0–16.1%, and conservative stress does not establish a robust winner. The professor's example costs USD 200/error and USD 2/abstention are assumed, not company estimates. Actual spend is separate; unknown amounts remain N/A.

## Contributions and review status

Pair A: the cost archive was already supplied by the team and was uploaded before this integration (see repository history). Pair B: trace-based outcomes, corrected routing replay, business decision, modified decision, evidence and slide assembly (AI-assisted work requested by Mahij Gosai). Working analysis is available for Pair C's independent confirmation; individual assignments and reviewer names must be confirmed by the team. No other member's review or contribution is claimed without evidence. The review files state which computations were independently checked by code. Maurine has recorded the human Pair B review in [review-B.md](../td3/review-B.md); Pair A and Pair C human confirmations remain pending.

## Verification and next steps

Rebuild offline from a fresh clone using the commands in [td3/README.md](../td3/README.md). No secret or model API key is needed. The day trace copies are replay data; scenario refusals are counterfactual. Run a held-out test on new questions, deploy deterministic SQL validation before delivering customer figures, and monitor a representative verified sample each week. Complete the human cross-review, oral and Moodle hand-in as required by the professor; these cannot be performed by an automated assistant on behalf of the team.
