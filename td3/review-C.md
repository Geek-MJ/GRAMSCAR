# Review C — recompute one Part A cost line

**Review record:** automated recomputation. No human Pair C sign-off is recorded.

Recomputed the original GPT-OSS-120B C11 trace: 632 input tokens × USD 0.33 + 418 output tokens × USD 0.71 = 505.34 per-million units, hence USD 0.00050534. Reasoning tokens are already included in completion tokens. Dated price: 2 Dec 2026, [day-prices.csv](day-prices.csv#L2). This matches the Part A call audit.

Finding/fix: the uploaded Part A script expects evidence/input-sha256.json but the latest upload placed the evidence files in the TD3 root. We restored the expected evidence directory and corrected path case in source links without changing the costs. This record establishes the automated check only.

Evidence: [Part A README](README.md), [traces](traces-td1.csv), [call-costs](call-costs.csv), [verify_part_a.py](verify_part_a.py).
