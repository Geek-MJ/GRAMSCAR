# Next-Generation AI

**Class:** DIA2  
**Subgroup:** DIA2_3 (GRAMSCAR)  
**Course pack:** `2026-10-18-students-1`

## Group members

- Mahij Gosai
- Cyril Ibrahim
- Valentin Fournel
- POUELMO NGONDIA Russine Maurine
- Yutong Cao
- Anais KAMTCHOUANG NONO
- Dinh Chi NGUYEN
- Rakesh Pallepogu
- Guilhem LE DU
- Soukaina Bahami

## Required repository structure

Keep this layout for every future contribution. Use lowercase session directories and the exact TD2 pair directory names. Do not add session files at the root.

```text
GRAMSCAR/
├── README.md
├── td1/
│   ├── README.md
│   └── traces, references, prompts and code
├── td2/
│   ├── README.md
│   ├── A-quorum/
│   ├── B-consensus/
│   └── C-routing/
├── td3/
│   ├── README.md
│   └── calculations, decisions, evidence and slides
└── reports/
    ├── td1.md
    ├── td2.md
    └── td3.md
```

[TD1](td1/README.md) · [TD2](td2/README.md) · [TD3](td3/README.md) · [TD1 report](reports/td1.md) · [TD2 report](reports/td2.md) · [TD3 report](reports/td3.md).

Each TD2 pair keeps its README and two cross-reviews inside its own folder. Put prior distinct versions or source archives in the relevant session's archive folder, not at the repository root. Before pushing, run `python3 td3/verify_structure.py`. The [migration map](td3/evidence/repository-layout-migration.json) records the original file locations.

## Environment

The project uses Python 3.10 or later, SQLite, and the `requests` library.

Our tested environment includes Python 3.12.15 and SQLite 3.34.1 on Oracle Linux 9.7 (WSL).

The language models are accessed through Groq and OpenRouter using free accounts. API keys are stored locally as environment variables.

**Database:** `boutique.sqlite`  
**SHA-256:** `0077e235adc2ca647b484e3083c98a6d7cae3ef3655ce366a299caf13398fec2`

## Reproducing the results

Use Python 3.10 or later. From a fresh clone:

```bash
git clone https://github.com/Geek-MJ/GRAMSCAR.git
cd GRAMSCAR
cd td1
python3 bootstrap_td1.py
python3 verify-data.py
python3 skeleton-multi-llm-en.py --rates --state traces-td1.jsonl
python3 skeleton-multi-llm-en.py --replay traces-td1.jsonl --state replay-check.jsonl --out replay-check.csv
```

The setup script downloads the official student kit `2026-10-18-students-1`, checks the ZIP SHA-256 and restores the original database and supporting files. Existing group results are not overwritten. The replay uses stored SQL responses and makes **no model API calls**, so no API keys are needed. The new `replay-check` files contain replayed results and must not be mixed with the original real traces.

## TD3 — Quantifying and deciding

The integrated results, reproducible scripts, three-slide presentation and decision evidence are in [td3/](td3/README.md). Read the [TD3 session report](reports/td3.md) and the [Pair B decision](td3/decision.md). The existing Part A archive is retained; the integrated table adds the original TD2 routing rule as the required line 6.
