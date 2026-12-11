# TD1 — Model benchmarking

We evaluated five models on the same twenty SQL questions. All original raw state and trace files, prompts, model configuration and reference answers are preserved here.

- [TD1 report](../reports/td1.md)
- [Merged traces](traces-td1.csv) and [JSONL state](traces-td1.jsonl)
- [Independent SQL reference answers](reference-td1.csv)
- [Five-model summary](five-model-summary-en.csv) and [question comparison](model-question-comparison-en.csv)
- [Model C report](model-C.md)
- [Prompts](prompts-en.md), [authorized models](modeles-autorises.json) and [group skeleton](skeleton-multi-llm-en.py)

## Reproduction

From the repository root:

```bash
cd td1
python3 bootstrap_td1.py
python3 verify-data.py
python3 skeleton-multi-llm-en.py --rates --state traces-td1.jsonl
python3 skeleton-multi-llm-en.py --replay traces-td1.jsonl --state replay-check.jsonl --out replay-check.csv
```

The bootstrap validates the pinned official kit archive and keeps the group's existing skeleton and model configuration. Replay uses the original stored SQL, not new model API calls. The archive is required for the database and runtime helpers; the TD2/TD3 trace-based calculations can run without it. The original traces are retained unchanged.
