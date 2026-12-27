# Supplement S1 · Module composition and the observed gain

**Post-protocol exploratory analysis.** The question arose after examining the original results. All six modules appeared in development. This supplement changes the weighting of the existing evaluation results only. It involves no training, new tuning, student-level access or change to the primary contrast. CCC remains the separate unseen-module evaluation.

![Weighted contributions to two Brier reductions. DDD and FFF supply the largest behavior gains. The change to XGBoost helps in EEE, FFF and GGG but hurts elsewhere.](../figures/09_module_contributions.png)

## How to read the calculations

In the [accepted module table](../results/module_results.csv), take raw scores for exactly ridge F1, ridge F3 and XGBoost F3. Each row in the following table uses the same enrollments across all three forecasts. A positive difference favors the second forecast.

| Module | Enrollments | Enrollment share | Ridge F1 − F3 | Squared loss saved | Signed share of net gain | Ridge − XGBoost at F3 |
|---|---:|---:|---:|---:|---:|---:|
| AAA | 314 | 4.82% | -0.000433 | -0.136 | -0.69% | -0.000579 |
| BBB | 1,662 | 25.49% | +0.001313 | +2.182 | +11.12% | -0.000566 |
| DDD | 1,249 | 19.16% | +0.005194 | +6.487 | +33.06% | -0.000488 |
| EEE | 947 | 14.53% | +0.003389 | +3.210 | +16.36% | +0.001819 |
| FFF | 1,637 | 25.11% | +0.004732 | +7.746 | +39.48% | +0.000392 |
| GGG | 710 | 10.89% | +0.000183 | +0.130 | +0.66% | +0.001931 |

All values are rounded for display. Contributions are computed before rounding. A reduction in Brier score across a module is the reduction in squared error per enrollment. Multiplying by enrollment count yields total squared loss saved. Dividing that amount by the signed total across all six modules yields the share. The denominator for the behavior gain is 19.61847647. A negative value offsets gains elsewhere.

- DDD and FFF together account for 2,886 of 6,519 enrollments (44.27%) and 72.55% of the reduction. DDD has the highest per-enrollment gain. FFF contributes more total improvement because it is larger. BBB holds about a quarter of enrollments but contributes 11.12% of the net improvement.
- The algorithm comparison uses F3 for both models. Its pooled gain of 0.00030733 combines losses in AAA, BBB and DDD with gains in EEE, FFF and GGG. Dividing by that small net difference would make percentages hard to interpret. The CSV reports signed changes in squared loss and in pooled Brier units, retaining the negative terms.
- The figure multiplies each module’s Brier gain by its enrollment share and then by 1,000 for readability. Summing the unrounded bars within each series and dividing by 1,000 gives the corresponding overall gain.

## Sensitivity to the evaluation mix

| Evaluation summary | Enrollments | Ridge F1 − F3 | Ridge − XGBoost at F3 |
|---|---:|---:|---:|
| Enrollment weighted | 6,519 | 0.00300943 | 0.00030733 |
| Equal module weights | 6,519 | 0.00239627 | 0.00041820 |
| Omit AAA | 6,205 | 0.00318362 | 0.00035216 |
| Omit BBB | 4,857 | 0.00358989 | 0.00060614 |
| Omit DDD | 5,270 | 0.00249178 | 0.00049591 |
| Omit EEE | 5,572 | 0.00294484 | 0.00005043 |
| Omit FFF | 4,882 | 0.00243195 | 0.00027881 |
| Omit GGG | 5,809 | 0.00335494 | 0.00010891 |
| Omit DDD and FFF (post-result) | 3,633 | 0.00148251 | 0.00054256 |

The pooled estimate gives each enrollment equal weight. The second row gives each module one sixth of the weight. For each omission, divide the remaining total reduction in squared loss by the remaining enrollment count. These changes affect the target average only. No student records are reassigned. Counts are enrollment counts because a student can appear in multiple modules.

The joint exclusion was chosen **after seeing the results**. The smaller gain describes a different evaluation mix. It supplies no formal test of heterogeneity. None of the six single omissions tests learning without the excluded module. All models and the original uncertainty intervals retain their original status. The intervals apply to their original estimands only.

## Files and checks

- [Module gains](module_gains.csv) gives the three raw scores, enrollment and outcome counts, fractions, gains and contributions. `behavior_sse_reduction` and `algorithm_sse_reduction` are differences in sums of squared errors. Each `_brier_component` divides that sum by 6,519. `behavior_contribution` divides by the total net behavior gain in summed loss units.
- [Evaluation summaries](evaluation_mix.csv) gives both weighting schemes, all six single omissions and the joint omission. Counts always describe the included enrollments and events, even when the scores receive equal module weights.
- [Reconciliation](reconciliation.csv) links these totals to the [accepted test results](../results/performance.csv) and [paired contrasts](../results/contrasts.csv). Shares are fractions. The F2 fraction is (F1 − F2) / (F1 − F3) for ridge, or 94.51%. The ratio of the behavior gain to the algorithm gain is 9.79. Both are descriptive and depend on the chosen comparison order and cohort.
- [Python](../code/14_modules.py) computes the tables using decimal arithmetic. [R](../code/15_check_modules.R) independently reconstructs the losses in matrices, differences totals and subtracts omitted blocks. See the [aggregate-only commands](../docs/Reproduction.md).

The original protocol, development evidence and accepted result tables have been retained unchanged.
