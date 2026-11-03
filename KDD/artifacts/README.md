# Verified real-data KDD artifacts

Canonical outputs come from validation/review_runs/Phase_05_V3 and are not synthetic. summary.json and results_summary.md report the actual fixed original protocol. Original uploaded outputs remain under reports/generated_artifacts and its preserved ZIP.

Six figures, selected frequent itemsets/rules, complete masked test cases, frozen protocol, source/runtime, preprocessing lineage, transformation/member audits, runtime and conditional uncertainty are retained. JSON model uses the same three training rules and popularity prior. Hybrid adds no hit@3 value over popularity in the evaluated cases; no online/causal uplift is claimed.

Verified artifacts may be versioned with reports; raw purchase-line data remains ignored. Member/basket hashes in evaluation evidence are reproducibility keys, not confidentiality guarantees. See reports/REPORT_VALIDATION.md and reviews/KDD_Final_Review_Summary.md for provenance, assumptions and manual steps.
