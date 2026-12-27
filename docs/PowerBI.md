# Power BI Desktop guide

Use a complete working copy at a **short local path**. Keep [Day28.pbip](../PowerBI/Day28.pbip), the report folder and the semantic model folder together. Open the PBIP with Power BI Desktop. The distribution omits the local cache by design. On first open select **Refresh now** on the *incomplete or no data* message, or use **Home → Refresh**. Let all six embedded tables finish. No student files, sign-in, credentials or source path changes are needed for these data.

## Reading the two Brier comparisons

Weekly Ridge means raw behavioral ridge F3. The dashboard **Skill** measure expresses the reduction relative to a constant forecast equal to the 2013 development withdrawal rate. For the 6,519 test enrollments its value is 1 − 0.12563922 / 0.12880881 = **2.46%**. The study’s **2.34%** uses entry ridge F1 as the reference, 1 − 0.12563922 / 0.12864865. Use unrounded scores when reconstructing the percentages.

[Supplement S1](../exploratory/README.md) is a separate comparison of evaluation weights. The dashboard retains the original aggregate model and denominators.

## Views

1. **Signals** compares six raw forecasts on the 6,519 primary enrollments. Select Weekly Ridge and check Brier 0.12564 and skill 2.46%. Clear the selection.
2. **Transfer** separates first-observed common-module students, first-observed CCC, and returning common-module students. All eligible includes those three sets and returning CCC. They cannot be added together. Filter to CCC and Weekly Ridge to see 1,238 enrollments, 26.2% observed and 10.6% predicted.
3. **Capacity** applies the same enrollment budget globally. At 10%, Weekly Ridge should show 651 reviews, 177 later withdrawals and 17.9% recall. XGB with submissions should show 215 and 21.8%.
4. **Groups** fixes F3 ridge at 10%. Select Gender and confirm selection of 6.8% for F and 12.9% for M. Coverage means recall. Attributes overlap and only supported levels appear.
5. **Participation** displays observed rates by ascending click range and population. For 2014J test and zero recorded clicks, 43 of 197 withdrew.

**Final visual check.** Collapse the editing panes or zoom to a comfortable level. Check labels, chart and table agreement, scrollbars on long lists, and reset each slicer. Navigate back to Signals. Work in a copy to keep local settings out of the release. Do not publish.

## Model integrity

[The generator](../code/11_powerbi.py) embeds 85 aggregate rows in six typed M tables. Estimators filters Forecasts, Transfer and Support by ModelKey, with the unique dimension on the one side. Audit and Patterns are independent summaries at fixed grains. Each numeric measure checks the filtered fact count before SELECTEDVALUE. Multiple distinct cells yield blank, including totals. A single filtered cell can legitimately repeat its value in the total row. Raw numeric columns and keys are hidden.

The [offline check](../code/check_bi.py) parses all fact rows against results, checks references and page bounds and reads the [live DAX receipt](../evidence/live_dax.csv). The [queries](../code/check_measures.dax) can be run separately in DAX query view. Each detail result is followed by a total check. The original comparison keyed all rows to the generated aggregate data. No model or personal detail is needed.

Tested in Power BI Desktop 2.161.851.0. The project refreshed from empty caches, all five pages rendered, and sample model and budget slicers changed their companion visuals. The final label-only revisions were checked on the affected pages with another fresh refresh and live measure comparison. The report has 37 visual containers including headings. For calibration curves and coefficient interpretation see the [full study](../report/Study.html).
