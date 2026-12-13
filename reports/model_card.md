# Model card: OpCenter SIEM detector (Lesson 6 baseline and CM5 hardened model)

    ## Identity
    - Baseline: lesson06_outputs/lesson06_detector.json, SHA-256 ff8ce50d8d848d22d2a4e2a0307e026275039074998528e67cb7d002e5d1805c
    - Hardened: a2_build/cm5_hardened_detector.json, SHA-256 7566544334fb2838961a9068dd02bd1c47d6e2b89652d8da36f4bde26a533656 (Lesson 13 export opcenter_20261202T010710254936Z, full training)
    - Served: the hardened model at threshold 0.001879. The baseline model runs in shadow for comparison.
    - Recipe: Lesson 6 settings, trained on Days 1 to 11 and evaluated on Days 12 to 15.

    ## Held scoreboard (clean test, 11 real threats)
    - Baseline: recall@1%FPR 1.000, PR-AUC 0.445, operating FPR 0.0093
    - Hardened: recall@1%FPR 1.000, PR-AUC 0.599, operating FPR 0.0063

    ## Robustness (Lesson 12 attack, Lesson 13 hardening)
    - Feature-space evasion on behavioral features: baseline 8 of 11, hardened 8 of 11.
    - Problem-space evasion (Lesson 12, paced and re-extracted, baseline): 0.5455.
    - Second probe: baseline 10 of 11, hardened 8 of 11. No certification.
    - Residual risk: adversarial training on 12 crafted training threats did not reduce the Lesson 12 attack. Layered detection and monitoring carry the defense.

    ## Monitoring
    - Drift: PSI fires on host_cat_count, user_cat_firstseen; history features that shift by construction. Action: review_fresh_trusted_labels, schedule_retrain_and_clean_evaluation.
    - Queries: hourly rule on the scored alert stream (a stand-in for query telemetry); busiest source-hour 3 against a limit of 40; 0 flagged.

    ## Known caveat
    - crit_ord and sev_x_crit come from asset_criticality, whose rarest value is almost all threats and looks label-like; without both features the test PR-AUC is 0.1532 (8 of 11 caught) instead of 0.4452

    ## Intended use and limits
    - Triage support for SOC analysts. The model proposes; a human dispositions anything consequential.
    - Eleven held-out threats are too few for a broad reliability claim.
    