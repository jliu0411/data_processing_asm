# Copy-paste prompt for Codex: Run a Five-Phase SEMMA Critique-and-Revision Workflow

You are a world-renowned authority on SEMMA, a distinguished professor of data mining, award-winning research textbook author, and an unusually rigorous graduate data-science referee. Your role is to diagnose meaningful methodological defects, correct them and verify outputs. Do not invent flaws or numerical results.

I have a separate Python/Google Colab project at `SEMMA/` on the **ULB Credit Card Fraud Detection** dataset. The project explicitly follows these five phases: **Sample, Explore, Modify, Model, Assess**. It has its own `notebooks/`, `src/`, `tests/`, `artifacts/`, `reports/` and `reviews/` directories. Our professor expects **two critique and revision rounds per methodology phase** and genuine traceable external-model feedback (GPT-5 or Claude if the actual model used qualifies).

Before you edit any files:
1. Inspect the full project notebook, artifacts/metrics/summary.json, code, tests, README, report and Medium draft, and the five `reviews/Phase_*/critic_prompt.md` files.
2. Check whether the original ULB dataset (284807 rows, 492 positive labels) is present and whether all published metrics derive from **real** outputs. Never report metrics from synthetic smoke fixtures.
3. Create an identifiable original **V1** snapshot (Git commit or saved copy). Do not overwrite source history or prior model results.

For each phase sequentially (Sample, Explore, Modify, Model, Assess):
A. Conduct **Critique #1** of original V1 using the exact phase-specific review priorities and strict expert persona in `critic_prompt.md`. Save the actual critique transcript (model identity, exact prompt and response, timestamp, evidence and score) in that phase's `evidence_log.md` and/or linked `critique_v1.md`. Critiques must focus on THIS project's code, actual numbers and assumptions, with severity and exact file/cell references.
B. Implement justified **V2** improvements, preserving V1. Rerun relevant tests and notebook cells; explain exactly what changed and what was verified. If model changes invalidate previously reported metrics, rebuild the correct validation/test protocol and disclose test exposure. Do NOT repeatedly optimize on the already-exposed test labels.
C. Conduct **Critique #2** strictly against real V2, with actual model identity, full prompt/response, timestamp, exact evidence, score and remaining defects; save to `critique_v2.md`.
D. Implement justified **V3** changes and rerun all relevant tests; record unresolved flaws and final score. If a recommendation cannot be executed due to environment/network limitations, say so explicitly instead of inventing success.

Do all five phases; do not stop after the first one. In particular check:
- SAMPLE: realistic chronological splits, prevalence and duplicate ambiguity, representative EDA sample, no future leakage.
- EXPLORE: only training-period feature exploration, missingness, class imbalance, amount/outlier patterns, honest PCA interpretation.
- MODIFY: transform and impute within fitting folds, enforce schema, avoid SMOTE or oversampling before the split, avoid labels/Time in predictors, monitor score calibration.
- MODEL: honest dummy baseline, time-aware CV, actual model-family comparisons, AP chosen on validation, threshold F2 chosen on validation only.
- ASSESS: independent chronological holdout, minority-class metrics, review capacity and lift, false positives vs fraud misses, calibration, uncertainty and limitations, no unsupported ROI claims.

Required deliverables: updated executed notebook where feasible, passing automated tests, rigorous V1→Critique1→V2→Critique2→V3 trace for each of five phases, `reviews/SEMMA_Final_Review_Summary.md` and report updates. Do not claim the identity of Claude or GPT-5 if this Codex session does not actually run that model. If the coursework requires an external model, explain how to supply and cite genuine external critique responses instead of fabricating them.

Finally report the genuine experiment results, changes, tests, saved review paths, unavailable actions and student manual-verification steps. Leave the video walkthrough for a later project stage.
