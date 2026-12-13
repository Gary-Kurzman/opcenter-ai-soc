# OpCenter: an AI-augmented SOC triage system

Capstone project from ELVTR's **AI-Aided Cybersecurity** program (October to December 2026) by **Gary Kurzman**.

OpCenter takes the alert stream from a simulated enterprise SOC and cuts it down to the handful that an analyst should look at first. It layers a supervised detector, a behavioral (UEBA) scorer and threat-intelligence enrichment, so activity that slips past one layer can still be caught by another. I then attacked my own detector, hardened it, audited it for unfair review burden and documented what it still misses.

![System map](docs/system_map.png)

## Results

| Measure | Result |
|---|---|
| Alert volume | About 8,003 SIEM alerts per day reduced to about 60 for analyst review |
| Detection (held-out window, 11 real threats) | Recall 1.0 at a 1% false positive rate |
| PR-AUC | 0.445 (baseline) to 0.599 (hardened model) |
| Operating false positive rate | 0.0093 (baseline) to 0.0063 (hardened model) |
| Feature-space evasion | 8 of 11 caught threats flipped (0.73) on both models: disclosed, not hidden |
| Problem-space evasion | 0.55 on the baseline |
| Fairness check | Disparate-impact ratio 0.66 between work-arrangement cohorts (improved from 0.56) |

Figures come from the files in [`reports/`](reports).

## What I built

| Notebook | Stage | What it does |
|---|---|---|
| [01](notebooks/01_data_pipeline.ipynb) | Data pipeline | Builds versioned, hashed feature tables from about 240,000 SIEM alerts and Entra ID sign-ins for about 3,800 accounts |
| [02](notebooks/02_supervised_detector_and_anomaly.ipynb) | Detection | Supervised SIEM alert detector (scikit-learn, XGBoost) plus an unsupervised anomaly layer |
| [03](notebooks/03_feature_engineering_and_dashboard.ipynb) | Features and dashboard | Feature engineering and selection, UMAP projection and a Streamlit analyst dashboard |
| [04](notebooks/04_ueba_behavioral_scorer.ipynb) | UEBA | Scores how each account behaves over time against its peer group |
| [05](notebooks/05_cti_enrichment.ipynb) | Threat intelligence | Extracts indicators from a 22-report CTI corpus and enriches alerts with them |
| [06](notebooks/06_adversarial_evaluation.ipynb) | Adversarial testing | Evasion attacks on the detector, adversarial training and a serving decision with a rollback rule |
| [07](notebooks/07_governance_bias_audit.ipynb) | Governance | Bias audit of the behavioral scorer and a governance memo |
| [08](notebooks/08_integrated_system.ipynb) | Integrated system | Runs the full stack over 30 days, monitors drift (PSI) and seals hunt predictions for blind scoring |
| [09](notebooks/09_triage_agent.ipynb) | Triage agent (extra credit) | An LLM triage agent wired to the system's tools, with every consequential action human-gated |

Key write-ups: [deployment brief](reports/deployment_brief.md), [model card](reports/model_card.md) and [governance memo](reports/governance_memo.md).

## Design choices

- **Human in the loop.** The model proposes and an analyst decides on anything consequential.
- **Reproducible artifacts.** Every model and feature table is pinned by SHA-256 hash and checked before use.
- **Shadow deployment.** The hardened model serves while the baseline runs in shadow, with a written rollback rule.
- **Honest limits.** Evasion and fairness gaps are measured and disclosed rather than hidden.

## Limits

- Eleven held-out threats are too few for a broad reliability claim.
- Adversarial training did not reduce the evasion rate. Layered detection and monitoring carry the defense.
- Two features tied to asset criticality look label-like. Without them, PR-AUC drops to 0.153 (8 of 11 caught).
- The fairness finding is operational, not legal: the dataset has no protected attributes.

## Data and running it

The OpCenter dataset (SIEM alerts, sign-ins, NetFlow, user directory and CTI reports) was provided by the course and **is not included** in this repository. The notebooks keep their saved outputs, so results can be read without rerunning them.

To rerun them with access to the dataset, set `OPCENTER_DATA` to the data folder and `OPCENTER_ARTIFACTS` to a build folder. The triage agent can use a local model through Ollama (`OLLAMA_HOST`) or an OpenAI-compatible API key in a `.env` file. Never commit that file.

**Stack:** Python, pandas, scikit-learn, XGBoost, imbalanced-learn, UMAP, hmmlearn, sentence-transformers, Streamlit, Plotly, matplotlib, seaborn and Ollama.

## Credit

The notebooks started from course templates provided by ELVTR. The implementations, analysis and written findings are my own.
