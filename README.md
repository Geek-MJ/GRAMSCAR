# GRAMSCAR — Next-Generation AI

**ESILV · DIA2 · Subgroup DIA2_3**

Course pack: `2026-10-18-students-1`

We studied how language models answer numerical business questions using SQL, then compared individual models, majority voting and routing. Across the three sessions, we moved from measuring accuracy to choosing a configuration based on cost, reliability and the consequences of an incorrect answer.

## Submission

| Session | Work | Report |
|---|---|---|
| [TD1](td1/README.md) | Five models on 20 SQL questions; original traces and reference answers | [TD1 report](reports/td1.md) |
| [TD2](td2/README.md) | Quorum voting, shared errors and model routing | [TD2 report](reports/td2.md) |
| [TD3](td3/README.md) | Six-model comparison, costs, decision and withdrawal scenario | [TD3 report](reports/td3.md) |

[TD3 presentation](td3/slides.pptx) · [Final decision](td3/decision.md) · [Configuration results](td3/part-b-configuration.csv)

## Main findings

The fixed TD2 2-of-3 panel returned 18 correct answers and abstained twice. The original TD2 routing rule returned 20 correct answers on the same batch, including in the simulated withdrawal of GPT-OSS-120B with Qwen as fallback.

For customer-facing revenue figures, we recommend routing with an independent SQL check. The observed cost is lower than the fully priced alternatives under the assumed business losses. The result is based on 20 known questions; it does not establish a production error rate. Verification cost and actual Groq spend are not available in the recorded evidence.

## Reproduction

Python 3.10+ is required. The TD2 and TD3 checks run offline using the recorded traces.

```bash
git clone https://github.com/Geek-MJ/GRAMSCAR.git
cd GRAMSCAR
python3 td3/verify_structure.py
python3 td3/compute_part_a.py
python3 td3/verify_part_a.py
python3 td3/compute_part_b.py
python3 td3/verify_part_b.py
python3 td3/compute_uncertainty.py
```

[TD1 setup](td1/README.md) explains how to restore the pinned student kit and replay the recorded SQL on SQLite. The replay does not require API credentials. Original model outputs, prompts and references remain unchanged.

## Repository layout

```text
GRAMSCAR/
├── README.md
├── td1/
├── td2/
│   ├── A-quorum/
│   ├── B-consensus/
│   └── C-routing/
├── td3/
└── reports/
    ├── td1.md
    ├── td2.md
    └── td3.md
```

Each session contains its own README, source files and results. The TD2 pair folders contain their respective reviews. The layout is checked by [verify_structure.py](td3/verify_structure.py).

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
