# Model cards

## Common specification

**Purpose.** Compare probability forecasts of subsequent withdrawal, conditional on registration and continued enrollment at the end of day 28. Each row represents one student-module-presentation enrollment. These are retrospective research estimates at a single historical institution. Do not use them for student-level decisions.

**Data.** OULAD, 2013B/J training with 11,792 enrollments and 1,999 events. The principal 2014J test uses 6,519 enrollments and 987 events. [Information sets](Features.md) accumulate from F0 to F4. Training, selection and calibration never use 2014 outcomes. Models use observed event frequencies with no class weighting, oversampling, synthetic cases or tuned operating thresholds.

**Estimation.** Seed 61028. One-hot categories ignore unseen levels. Numeric variables enter linear fits with learned standardization. Trees use the same underlying variables without standardization. No fitted imputations are needed under the explicit absence conventions. [Search scores](../results/search.csv) and [selected settings](../results/selection.csv) include the four development fold losses and selected mapping coefficients. Twelve learned base configurations have raw and mapped forecasts. Two prevalence benchmarks and four raw sensitivity configurations bring the total to 30.

| Family | Registered grid and result | Strength and limitation |
|---|---|---|
| Pooled / module rates | 2013 event frequencies, global fallback for unseen modules | Transparent calibration reference. Module rates are vulnerable to changed curricula. Pooled forecasts have no discrimination. |
| Ridge logistic | F0–F4, inverse penalty C in 0.001, 0.01, 0.1, 1, 10. Selected 1 for all. L-BFGS, tolerance 10^−8, cap 2,000. | Primary F1 versus F3. Smooth linear predictor on the logit scale. Correlation makes attribution to individual coefficients difficult. |
| Elastic net | F3, L1 share 0.5, C in 0.01, 0.1, 1. Selected 1. SAGA, tolerance 10^−5, cap 18,000. | An alternative penalty. The selected upper grid boundary leaves open other penalties. The F3 Brier score was 0.12565 against 0.12564 for ridge. |
| Random forest | F3/F4, 220 trees, square-root feature sampling, minimum leaf 5, 20, 60. Selected 60 and 20, respectively. | Interaction-capable bagging. Primary raw F3 Brier was 0.12542. Smoothing and calibration depend on leaf support. |
| XGBoost | F1–F4, histogram logistic, depths 2 or 4 crossed with 70 or 180 rounds. Selected 4 and 70 for each. Learning rate 0.05, minimum child weight 10, L2 = 2, row and column fractions 0.85. | Nonlinear comparator. F3 raw Brier 0.12533. F4 raw 0.12346 with additional participation information. Splits learned in one curriculum can transfer poorly. No duplicate gradient booster was needed. |

**Calibration.** Each mapped forecast uses a positive-slope development logistic fit on the selected out-of-fold log odds. In 2014J the mapped XGBoost F4 score was 0.12332 but log loss deteriorated. F3 XGBoost worsened from 0.12533 to 0.12541. The primary contrast is raw and remains unchanged.

**Risks.** Test prevalence, study history and module offerings affect interpretation. Unknown membership maps to zero indicators. Access, course design, administrative timing and historic demographic categories may act as proxies. Limited support, unequal selection and missing records rule out fairness or individual benefit claims. No fitted objects or student probabilities are distributed. [Evaluation definitions](Methods.md) specify every denominator.
