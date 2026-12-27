# Provenance, reuse and related research

## Data credit

Jakub Kuzilek, Martin Hlosta and Zdenek Zdrahal. Open University Learning Analytics Dataset (2015). [UCI 349](https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset) · [Dataset DOI](https://doi.org/10.24432/C5KK69) · [Source ZIP](https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip) · [Scientific Data description (2017)](https://doi.org/10.1038/sdata.2017.171).

UCI identifies this dataset as [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). The license permits sharing and adaptation, including commercial use, subject to attribution, the license link, identifying changes and retaining applicable notices. Do not imply endorsement or impose additional restrictions on the licensed material. The license does not remove privacy obligations. This repository distributes only derived aggregates and new analytical materials. The source license is identified specifically for OULAD. No blanket grant for unrelated software is inferred.

Changes comprise validation of links, date and outcome exclusions, feature derivation, statistical modeling, aggregate comparisons, pooling sparse calibration bins and preparing figures and dashboards. The original compressed file and eight original members remain private. The [legacy address](https://analyse.kmi.open.ac.uk/open_dataset) led to the [OU Analyse project](https://research.stem.open.ac.uk/ouanalyse/) at review. The UCI snapshot, its included OULAD.names and the publication determine the actual data used.

The HTTPS download on 27 December 2026 UTC yielded 46,748,244 bytes. SHA-256 was `f2ed1902616c1fe8d2824d872c0b7d2d72be435bf0124d077044fe4be2c6d3e4`. [Source evidence](../evidence/source.json) records the URL, acquisition time, ZIP member timestamps, sizes and digests. ZIP member times are archive metadata without guaranteed time zones. Each extracted member matched the decompressed archive stream. No independently signed publisher digest was available. A different upstream file requires investigation before use.

## Scientific context

The dataset and the day-28 question both have substantial precedent. The comparison here separates grade-free engagement from submission visibility and holds the test cohort constant across models. Six common modules and a new module address different transfer questions. The [manuscript](../report/Study.pdf) discusses these papers alongside the new results.

- [Sánchez Trujillo and colleagues (2026)](https://doi.org/10.3390/data11110281) study future withdrawal among students still at risk. Their reported day-28 set of 27,515 and AUROC of 0.687 are contextual. This study applies stricter administrative reconciliation and a specific first-observed temporal test.
- [Lin, Zhang and Yuan (2026)](https://doi.org/10.3390/app162412264) consider cross-presentation shift and label availability. We use a processing allowance beyond conservative end bounds. Calendar months do not reveal actual posting dates.
- [Wu, Jia and Pham (2026)](https://doi.org/10.3389/feduc.2026.1917092) examine four-week prediction of a composite academic outcome. Grade availability, sensitive attributes and group errors can change operational conclusions. This report retains academic failure without withdrawal as a non-event.
- [Kapoor and Narayanan](https://www.sciencedirect.com/science/article/pii/S2666389923001599) motivate explicit leakage controls. [Van Calster and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC6912996/) motivate separate assessment of calibration, and [Saito and Rehmsmeier](https://doi.org/10.1371/journal.pone.0118432) discuss precision and recall under class imbalance.
- [Scikit-learn’s correlation example](https://scikit-learn.org/stable/auto_examples/inspection/plot_permutation_importance_multicollinear.html) illustrates how related features substitute for each other. [Hardt, Price and Srebro](https://proceedings.neurips.cc/paper_files/paper/2016/hash/6a9659feb1216f14f7384ba499518b38-Abstract.html) define group error criteria. [Rets and colleagues](https://doi.org/10.18608/jla.2023.7743) address ethical practice in educational analytics. None supplies an operational mandate for outreach.

References were reviewed during the study. This was a focused review without a systematic search protocol.
