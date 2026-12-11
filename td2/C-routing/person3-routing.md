# TD2 — Person 3: Routing simulator implementation

## Implementation
The simulator implements Person 2's family-level routing policy. The professor's original `atelier-routage.py` is **not included** in the supplied GRAMSCAR ZIP, so this is a standalone substitute, not an edit of the professor's code. Its seven scenarios, capacity numbers, refill times, and subscription route examples are synthetic. It makes no API calls. The results describe the standalone simulator rather than an instructor-script comparison.

## How to run
From the repository root, run:

```bash
python3 td2/C-routing/atelier-routage-person3.py
python3 td2/C-routing/atelier-routage-person3.py --scenario deferrable
python3 td2/C-routing/atelier-routage-person3.py --scenario deferrable --prefer-wait
```

## Person 2 routing choices implemented
- F1: GPT-OSS-20B, 6/6 (100%).
- F2: GPT-OSS-120B, 4/4 (100%).
- F2b: GPT-OSS-20B, 2/2 (100%), selected among tied models; the price tie is unverified.
- F3: GPT-OSS-20B, 4/4 (100%).
- Combinations: GPT-OSS-20B, 4/4 (100%).

The source `five-model-summary-en.csv` combines F2 and F2b as `age_results`. The separate F2/F2b scores agree with Person 1's family table. The simulator does not infer unavailable family scores for other candidates.

## RESOURCES
`load_models()` loads five real model identities and TD1 summary evidence from the GRAMSCAR CSVs. It adds Person 2's family scores and preference. `configure()` creates illustrative quota, refill and subscription capacity conditions. The simulation's `route='subscription'` flags are hypothetical: they are not proof that the corresponding exact-model subscription is available or purchased. No actual prices or quota balances are inferred.

## choose()
1. Consider only models with supported TD1 accuracy evidence for the requested family.
2. Prefer Person 2's family model; use eligible alternatives as fallback.
3. Internal dashboard: `none` only for an available **free** route with 100% observed accuracy on that family; otherwise 3-of-5 quorum or deterministic validation.
4. Customer-facing: 3-of-5 quorum or deterministic validation regardless of accuracy.
5. Payout: deterministic SQL validation or human review regardless of accuracy.
6. Use eligible free allocation now; otherwise default to available included subscription capacity now; otherwise defer to eligible free refill within deadline; otherwise abstain.
7. `--prefer-wait` reverses subscription-before-defer when a task can wait and conserving subscription allocation is valuable.

**Important:** `run` only selects a route; it does not perform quorum, SQL validation or review. The verification requirement must be enforced by a real downstream service before returning consequential results.

## Seven illustrative scenario outcomes
See [person3-scenario-results.txt](person3-scenario-results.txt) for recorded simulator results. The cases are: free_ready, subscription_ready, deferrable, deadline_too_soon, customer_checked, payout_checked, all_unavailable. The `deferrable` example demonstrates the priority reversal with `--prefer-wait`.

## Subscription and deferral priority
An included subscription route with `cash == 0` and `allocation > 0` can run immediately, while a free route with `allocation == 0` must wait for refill. The supplied priority favors latency and immediate completion. If the task is nonurgent, its deadline exceeds the free refill time, and subscription allocation is scarce, waiting for free quota can be preferable. Neither route should be selected if it is ineligible for the family or cannot satisfy the required verification.

## Limitations

The original instructor simulator and its before/after outputs are not documented here. The F2b price tie and actual paid/subscription access remain unverified. Quota and refill settings are illustrative; the simulator selects a route and specifies a check without performing it.
