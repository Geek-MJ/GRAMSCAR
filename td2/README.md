# TD2 — Quorum, consensus and routing

| Pair | Deliverables |
|---|---|
| [A — Quorum](A-quorum/README.md) | Voting implementation and outcomes; [review 1](A-quorum/review-1.md), [review 2](A-quorum/review-2.md) |
| [B — Consensus](B-consensus/README.md) | C02 shared wrong consensus and SQL diagnosis; [review 1](B-consensus/review-1.md), [review 2](B-consensus/review-2.md) |
| [C — Routing](C-routing/README.md) | Family accuracy, [routing policy](C-routing/PARTC.md), [simulator](C-routing/atelier-routage-person3.py); [review 1](C-routing/review-1.md), [review 2](C-routing/review-2.md) |

See the [TD2 session report](../reports/td2.md) and [TD1 trace evidence](../td1/traces-td1.csv). Historical variants are retained in the corresponding pair's archive folder.

## Reproduction (from the repository root)

```bash
python3 td2/B-consensus/vote_2b.py td1/traces-td1.csv C02
python3 td2/B-consensus/find_shared_wrong.py --case C02 --reference td1/reference-td1.csv --output td2/B-consensus/c02-votes.json
python3 td2/C-routing/atelier-routage-person3.py
```

These three scripts use the existing traces and do not call an API. The routing simulator uses illustrative quota scenarios. To execute the diagnostic SQL itself, first restore the pinned TD1 database using the TD1 bootstrap.
