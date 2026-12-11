# Review A — recompute Pair B's decision

**Review record:** automated recomputation. No human Pair A sign-off is recorded.

Recomputed: baseline TD2 routing, 20/20 right and 0/20 wrong or abstaining. Call audit totals USD 0.00498843; divided by 20 gives USD 0.0002494215. Adding zero observed loss components leaves the same total. This uses the original TD2 family routing, not the age/non-age proposal.

Finding/fix: the original Part A line 6 was a new TD3 proposal (19/20 right); the required line now appears separately as routing_td2, and the original proposal is retained. The check is specified but not executed or costed. The record establishes the automated recomputation only.

Evidence: [decision](decision.md), [audit](td2-routing-calls.csv), [verify_part_b.py](verify_part_b.py).
