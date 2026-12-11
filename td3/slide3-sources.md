# Oral presentation — figure-to-evidence map

All commands are from the repository root. Rebuild with `python3 td3/compute_part_a.py && python3 td3/compute_part_b.py`.

| Figure on slides 2–3 | Value | Evidence and inputs |
|---|---|---|
| Error cost | USD 200 | Illustrative Lecture 3 sections 30–34; stated in [decision.md](decision.md), constant ERROR in [compute_part_b.py](compute_part_b.py) |
| Abstention cost | USD 2 | Same source, constant ABSTAIN |
| Routing outcomes | 20/20 correct, 0/20 wrong, 0/20 abstentions | [part-b-decisions.csv](part-b-decisions.csv), configuration routing_td2 C01–C20; all values checked against [reference-td1.csv](../td1/reference-td1.csv) |
| Routing baseline call cost | USD 0.0002494215/question | [td2-routing-calls.csv](td2-routing-calls.csv): all C01–C20 calls, exact trace lines, tokens and prices; sum 0.00498843 / 20; [day-prices.csv](day-prices.csv#L2-L3) dated 2026-12-02 |
| Actual spend (supporting evidence) | N/A | [part-b-configuration.csv](part-b-configuration.csv) row routing_td2, actual_spend_evidence; native cost blank |
| Routing total | USD 0.0002494215/question | [decision-costs.csv](decision-costs.csv) row routing_td2; call cost + 0/20 × 200 + 0/20 × 2 |
| 20B total | USD 20.000198001/question | [decision-costs.csv](decision-costs.csv) row gpt_oss_20b; [call-costs.csv](call-costs.csv), all 20B-alone calls, [day-prices.csv](day-prices.csv#L3) |
| 120B total | USD 10.0003946465/question | [decision-costs.csv](decision-costs.csv) row gpt_oss_120b; [call-costs.csv](call-costs.csv), all 120B-alone calls, [day-prices.csv](day-prices.csv#L2) |
| Tipping point | USD 0.000514205/error | [Pair C tipping point](Analyse_Pair_C/tipping-point.md); [decision-metrics.json](decision-metrics.json); (0.0002494215 − 0.000198001)/(2/20) |
| Wilson 95% interval | 0%–16.1130% | [compute_part_b.py](compute_part_b.py), wilson(0,20); [decision-metrics.json](decision-metrics.json) |
| Stressed total | USD 32.22627452/question | [analysis.md](analysis.md); upper bound × 200 + routing calls |
| Modified route cost (supporting scenario) | USD 0.000348143/question | [td2-routing-calls-modified.csv](td2-routing-calls-modified.csv), [day-prices.csv](day-prices.csv#L2-L4); total 0.00696286 / 20 |
| Withdrawal increment (supporting scenario) | USD 0.0000987215/question | [decision-metrics.json](decision-metrics.json); difference of two routing totals |
| Modified outcome (supporting scenario) | 20/20 correct, 0/20 wrong, 0/20 abstentions; 24 attempts, 4 refusals | [part-b-configuration-modified.csv](part-b-configuration-modified.csv), routing_td2; [td2-routing-calls-modified.csv](td2-routing-calls-modified.csv), F2 C02/C08/C09/C11 |

Slide 1 presents Pair A's original proposed routing and paid-route comparison; see [configuration-comparison-en.csv](configuration-comparison-en.csv). The combined deck preserves the team's supplied slide: Ling's zero refers to recorded free-tier native spend, not a known paid API-equivalent price (N/A). Quorum abstentions can also result from insufficient agreement, not only refused calls. Slide 2 uses the integrated Part B table, including the original TD2 routing. Slide 3 uses the [Pair C analysis](Analyse_Pair_C/limits_conclusion.md); the C19 wrong consensus is documented in [decision.md](decision.md) and [part-b-decisions.csv](part-b-decisions.csv). The withdrawal figures above are supporting evidence for oral questions rather than displayed figures in the combined deck.

Automated evidence checks are recorded in [verify_part_b.py](verify_part_b.py). A separate human cross-pair slide-link check is not recorded.
