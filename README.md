# Predicting student withdrawal after four weeks

**Research portfolio • Study 06 • Version 1.0**  
Retrospective prediction in the Open University Learning Analytics Dataset (OULAD)

[Scientific report (PDF)](report/Study.pdf) · [Offline HTML](report/Study.html) · [Power BI project](PowerBI/Day28.pbip) · [Verification and reproduction](docs/Reproduction.md)

How much information does a month of recorded study activity add beyond what is known at registration? On a later cohort of previously unseen students, simple activity summaries supplied most of the measurable gain. More complex models gave smaller and less consistent gains when given the same information.

![Paired Brier gains with 95% student-cluster intervals. Adding activity gives a clearer improvement than adding weekly features or changing to boosting.](figures/01_gains.png)

Positive values favor the change shown. The axis multiplies Brier reductions by 1,000. Comparisons use raw ridge probabilities except for the switch to boosting. [Paired estimates](results/contrasts.csv) and [refitting sensitivity](results/refit_interval.csv) are available separately.

## What changed in the later cohort?

The 2013 development sample contained 11,792 enrollments. The primary October 2014 evaluation comprised 6,519 enrollments of 6,517 students in six returning modules. At the close of day 28 they had no earlier OULAD record and were still enrolled. **987 subsequently withdrew (15.14%).** Academic failure alone was a non-event.

| Information available | Estimator | Brier ↓ | AUROC ↑ | Average precision ↑ | Later withdrawals in 651 slots |
|---|---|---:|---:|---:|---:|
| Entry (F1) | Ridge | 0.12865 | 0.569 | 0.188 | 135 |
| Aggregate activity (F2) | Ridge | 0.12580 | 0.619 | 0.228 | 181 |
| Including weekly patterns (F3) | Ridge | 0.12564 | 0.621 | 0.231 | 177 |
| Same F3 | XGBoost | 0.12533 | 0.626 | 0.232 | 186 |
| Adding submissions without grades (F4) | XGBoost | 0.12346 | 0.642 | 0.266 | 215 |

The prespecified raw ridge F1 to F3 reduction was **0.00301**, or 2.34% of entry loss. The 95% paired student-bootstrap interval was 0.00212 to 0.00384 with fixed forecasts and 0.00178 to 0.00359 after resampling both populations and refitting at selected penalties. The F2 to F3 and ridge to XGBoost F3 intervals included zero. [All forecasts](results/performance.csv) include baseline rates and logistic recalibration fitted on development predictions.

**Why the dashboard shows 2.46%.** The primary 2.34% reduction uses entry ridge F1 as the reference (Brier 0.12865). The dashboard compares the same F3 forecasts (0.12564) with a constant prediction equal to 2013 development prevalence (Brier 0.12881). Both calculations use unrounded losses.

F2 achieved **94.51%** of the observed F1 to F3 gain. The behavior gain was **9.79 times** the gain from replacing ridge with XGBoost at F3. These ratios describe point estimates for this cohort and feature sequence. The small algorithm difference makes the multiple unstable. It cannot establish equivalence.

## How much did the module mix matter?

**Post-protocol exploration.** After reviewing the results, we examined the six modules already represented in training. DDD and FFF supplied 72.55% of the net improvement from 44.27% of enrollments. AAA had a small negative contribution. Equal module weighting gave a gain of 0.002396 compared with 0.003009 per enrollment. Omitting DDD and FFF jointly left 3,633 enrollments and a gain of 0.001483.

Only the evaluation weights changed. No model was retrained or selected. The observed differences do not establish statistical heterogeneity. CCC remains the separate evaluation on an unseen module.

[Supplementary table and figure](exploratory/README.md) · [Module gains](exploratory/module_gains.csv) · [All omission summaries](exploratory/evaluation_mix.csv) · [Reconciliation](exploratory/reconciliation.csv)

## Where the forecasts break down

- **Calibration.** The F3 ridge mean of 14.80% was close to the event rate. Its calibration slope was 0.630. The lowest risk band averaged 3.37% predicted against 11.62% observed.
- **Transfer.** In the new module CCC, that model predicted 10.62% against 26.17% observed among first-observed students. An AUROC of 0.663 did not ensure accurate probabilities.
- **Selection.** Under a common 10% enrollment budget, selection was 6.77% for the historical F category and 12.88% for M despite similar event rates. Omitting protected fields did not remove disparities.
- **Use.** F3 ridge missed 810 of 987 withdrawals under that budget. No intervention was evaluated. These estimates have no established use for individual decisions.

![Observed and predicted withdrawal rates for each module, showing strong underestimation in GGG and the separate CCC evaluation.](figures/05_transport.png)

This study has a single final time origin at one historical institution. Month bounds and a 60-day processing margin approximate label availability. Exact release dates and contemporaneous field snapshots are unavailable. Later withdrawal is an administrative outcome with variable follow-up. The [local protocol](docs/Protocol.md) records intake knowledge before model comparison.

## Explore and verify

| Purpose | Materials |
|---|---|
| Design and provenance | [Study methods and result index](docs/Methods.md) · [Sources and reuse](docs/Sources.md) · [Pre-fit record](evidence/registration.json) · [Development freeze](evidence/development.json) |
| Data and models | [Schema and feature dictionary](docs/Features.md) · [Model cards](docs/ModelCards.md) · [Search](results/search.csv) · [Selection](results/selection.csv) |
| Evaluation | [Calibration](results/calibration.csv) · [Subgroups](results/subgroups.csv) · [Budgets](results/capacity.csv) · [Subgroup budgets](results/subgroup_capacity.csv) |
| Interactive use | [Desktop instructions](docs/PowerBI.md) · [Aggregate model](PowerBI/Withdrawal.SemanticModel/definition/model.tmdl) |
| Reproduction | [Code](code/verify.py) · [Environment and commands](docs/Reproduction.md) · [Checks and corrections](docs/Verification.md) · [File fingerprints](MANIFEST.sha256) |

From a clean extraction run `python -B code/verify.py` with Python 3.11 or later. The aggregate check is offline and uses the standard library. Download the HTML and open it locally for the self-contained edition. For Power BI, keep the complete project together and refresh the embedded data on first open. The repository contains no raw records, linked identifiers, individual probabilities, fitted estimators or local database.

## Attribution and responsibility

Derived from [Kuzilek, Hlosta and Zdrahal, OULAD, UCI (2015)](https://doi.org/10.24432/C5KK69), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The team described the data in [Scientific Data (2017)](https://doi.org/10.1038/sdata.2017.171). This study linked and filtered records, derived features and created models, aggregate tables and visualizations. No source endorsement is implied.

The portfolio owner directed the research and is responsible for scientific interpretation and release decisions. Codex assisted with research, implementation, computation, verification, visualization and writing. ChatGPT assisted with planning and independently checked the reported aggregate calculations. That assessment did not involve refitting models from student records. No external peer review or prospective validation is claimed.
