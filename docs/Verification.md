# Verification and corrective actions

## Timeline and boundaries

The [intake record](../evidence/intake.json), [source fingerprints](../evidence/source.json) and [protocol](Protocol.md) document the state before comparative fitting. Local timestamps used UTC−06. The recorded registration is 01:48:48 UTC on 27 December 2026. The development freeze is 01:53:28 UTC. The completed 2014J scoring record follows at 01:53:47 UTC. These are local records without a third-party time authority. The full source was available at intake. No prospective outcome blindness is claimed.

| Check | Independent route and scope | Result |
|---|---|---|
| Intake | Compare seven tables, primary and foreign keys and nine join counts. Cross-check with direct CSV enumeration. | 28,785 students, 32,593 enrollments, 10,655,280 interaction fragments, 39,605,099 clicks |
| Time boundary | Remove future activity and submissions. In a second reconstruction add 100,000 to future counts and invert future banking flags. | 32,577 entry rows unchanged within 10^−12. Largest absolute deviation 1.11 × 10^−16. Intake and feature totals have different exposure rules. |
| Feature calculation | [Independent CSV code](../code/08_recount.py) rebuilds keys, eligibility, outcomes, activity and submission features. | [575,820 numeric comparisons](../evidence/independent_source.json) across 27,420 eligible enrollments. Zero student overlap for the main test. |
| Inputs | Match allowlists and fitted feature names. Replace prohibited fields in each main base configuration. | [No changes above tolerance](../evidence/feature_allowlist.csv) and identical input matrices for 12 configurations. |
| Probabilities | Reconstruct counts, transformed linear predictors, leaf fractions, native boosted margins and recalibration. | [273,690 values](../evidence/probability_checks.csv) on 9,123 enrollments. Largest discrepancy 4.29 × 10^−8 or less. The fitted trees and coefficients are shared. |
| Performance | [R implementation](../code/09_metrics.R) uses midranks, complete tie blocks, binomial density and logistic fitting. | [R checks](../evidence/independent_R.csv) cover 30 primary forecasts, 31 paired gains and fixed intervals, refit-difference arithmetic, 120 budgets, 450 supported group estimates and 1,800 subgroup budgets. Maximum discrepancy below 7 × 10^−9. |
| Reports | PDF text, tables, pixels and link destinations compared with HTML. Offline browser navigation at widths 390 and 1,366 pixels. | 21 sections, 738 content elements, nine matching images and 15 matching outbound links. External sites may change. |
| Dashboard | Read-only queries on refreshed local Desktop. Separate static check against analytical CSVs. | [25 measures and 396 evaluated values](../evidence/live_dax.csv) with blank multi-cell totals. [Inspection notes](PowerBI.md). |

Independent implementations share the data and endpoint specification. Mapping checks reuse base probabilities. The R analysis does not repeat model fitting or generate the original bootstrap samples. The student bootstrap assumes the observed offerings are fixed. Raw data are necessary to re-establish participant-level links, continuous score order and original model fitting. The package permits aggregate checks without these records.

## Version 1.0 supplement

ChatGPT independently reconciled the original aggregate performance, the 31 paired differences, bootstrap interval summaries, calibration totals, selected grid minima and capacity calculations. This assessment used reported aggregates. It did not retrain models from student records.

After that review, [Supplement S1](../exploratory/README.md) examined the distribution of the accepted gain. The Python implementation used decimal module means and the R implementation independently subtracted blocks of summed loss. All 163 numeric comparisons agreed within 9 × 10^−14. Each reaggregation retained the same fitted forecasts. No new inference or model selection was performed. All 32 original result CSVs, the original protocol, the full evidence directory, the first eight figures and all Power BI files remain unchanged.

The Power BI project opened and refreshed in a clean working copy. Targeted live queries confirmed six row counts, the F3 score and skill, the CCC mean, the 10% capture count and six blank measures under ambiguous totals. The earlier full DAX receipt remains the original check.

## Corrections during execution

- Intake initially treated the missing registration token as text. The binder stopped when comparing dates with 28. The final reader recognizes the question mark as missing. All relational checks subsequently passed.
- Elastic net reached a 3,500-iteration cap. The convergence warning stopped fitting. Raising the cap to 18,000 with the same solver, tolerance and grid allowed convergence. Completed candidate checkpoints were retained.
- An exact prediction equality assertion stopped before successful test scoring. The inputs were bit-identical. Forest reductions differed by at most 5.55 × 10^−17 on the corrected pass. The check now retains exact matrix equality and requires forecast differences below 2 × 10^−14. No tuning changed.
- Some fine calibration bins contained only one observation. Unpooled bins stay private. Only support-based pooled bins are released. Every published bin has at least 30 enrollments. No predictions or total losses were changed.
- The first Power BI prototype reported a cyclic reference. A renamed dimension and explicit M bindings refreshed successfully in clean copies. Activity labels were then ordered numerically and the transfer note clarified. The final aggregate verifier uses the source row keys for the filtered group table and the exact display labels.
- The report comparison identified a bullet that extracted as a control character. Replacing the separator resolved the text mismatch.

No raw execution trace, model object, rowwise score or source record is part of this repository.
