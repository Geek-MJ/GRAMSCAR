# Line 6 — replay of the actual TD2 routing rule

The official TD3 brief requires the rule in the repository. Part A's archive contains a **new** age/non-age policy (`routing_proposed_td3`); we keep it as an optional comparison, not as the required line 6.

We invoke `load_models()` and `choose()` in [atelier-routage-person3.py](../td2/C-routing/atelier-routage-person3.py), unchanged. Its existing family-case map and preferences are used before inspecting the answers. Each eligible free resource is assumed to have capacity available for the batch; no actual quota, latency or subscription availability is inferred. We select the customer use case, deadline 0 for immediate execution. The original implementation is an illustrative TD2 simulator; this is a trace-backed application of that rule, not a fresh API run.

| Family | Case IDs | Primary | On 120B withdrawal |
|---|---|---|---|
| F1 | C01 C04 C05 C06 C07 C20 | 20B | unchanged |
| F2 | C02 C08 C09 C11 | 120B | Qwen after one 404 |
| F2b | C10 C18 | 20B | unchanged |
| F3 | C03 C12 C13 C14 | 20B | unchanged |
| Combinations | C15 C16 C17 C19 | 20B | unchanged |

Baseline: 16 calls to 20B + 4 to 120B; 20 attempts, 20/20 cost coverage, 20 correct, API equivalent USD 0.00498843. Modified: 16 calls to 20B + 4 refused 120B attempts + 4 Qwen calls; 24 attempts, 4 refusals, 20/20 known-usage coverage, 20 correct, API equivalent USD 0.00696286. The 404 is simulated as required by the official modified case. For each F2 refusal, the same TD2 `choose()` selects Qwen when 120B is unavailable.

The outcome table measures selected model values **before** the required downstream check. We choose deterministic SQL verification rather than a quorum for the customer use case. Verification is not executed or costed in this replay. If its result cannot be established, the system must abstain.

Evidence: [baseline audit](td2-routing-calls.csv), [modified audit](td2-routing-calls-modified.csv), [baseline ballots](part-b-decisions.csv), [modified ballots](part-b-decisions-modified.csv). The correct result on all twenty is in-sample; do not infer general superiority.
