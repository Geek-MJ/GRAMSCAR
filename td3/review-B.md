# Review B — recompute the tipping point

**Status: AI-assisted Pair B pre-review requested by Mahij Gosai; Pair C's independent analysis and human cross-review confirmation pending.**

Recomputed from 20B versus original TD2 routing: (0.00498843/20 − 0.00396002/20) / (2/20) = USD 0.000514205/error. The loss of USD 200/error lies above that threshold. For 0/20 wrong, the Wilson upper bound is 1.96²/(20+1.96²) = 0.1611301255; USD 32.22627452 per question under the stated stress.

Finding/fix: observed routing superiority does not hold under an asymmetric upper-bound stress. The working analysis now states this explicitly, as well as in-sample bias and uncosted verification. A human Pair B member should compare with Pair C's actual analysis and record findings.

Evidence: [analysis](analysis.md), [decision-metrics](decision-metrics.json), [independent verification](verify_part_b.py).
