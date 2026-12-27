# Relational design and feature dictionary

The [intake program](../code/01_intake.py) constructs a private DuckDB database. Presentation P means `(code_module, code_presentation)`. Enrollment E extends P with `id_student`. Both parts of P are necessary. Identifiers are private join and grouping fields. See [row counts](../results/relations.csv), [join counts](../results/links.csv), [null counts](../results/missing.csv) and [calendar](../results/calendar.csv).

| Table | Grain and enforced linkage | Rows |
|---|---|---:|
| courses | Unique P | 22 |
| studentInfo | Unique E to P | 32,593 |
| studentRegistration | Unique E, exact match to information in both directions | 32,593 |
| assessments | Unique id_assessment to P | 206 |
| studentAssessment | Unique student and assessment, acquire P via assessment then verify E | 173,912 |
| vle | Unique P and id_site to P | 6,364 |
| studentVle | Multiple count fragments by E, site and relative date. Check both E and P plus site | 10,655,280 |

The seven source tables preserve multiple attempts. `enrolled` combines information, registration and courses. `submissions` links assessment records. `endpoints` gives a single sequential disposition, binary outcome and earlier-record flag per E. `entry` omits post-cutoff registrations. Separate activity and participation reductions join one to one only after summarization. The private analytical matrices use the complete E key. The analysis uses DuckDB for large joins and pandas for enrollment-scale calculations.

## Window conventions

Course starts at relative day 0. The landmark follows the end of day 28. For registration day r define s = max(1, r), e = 29 − s. Count only dates s through 28. First and last partial weeks stay on the course clock. For missing registration only, use 0 during feature construction for a possible sensitivity. Such records are excluded from the main analysis. A zero count means no qualifying record. Every presentation has activity on every day from 0 through 28, which does not guarantee student-level coverage.

Let c(d) be the daily sum of recorded fragments over all sites and C its total within the window. Set D = max(1, C). L(x) = ln(1 + x). Consecutive weeks cover 1–7, 8–14, 15–21 and 22–28. The union of rows through each set defines the inputs. See [SQL and transformations](../code/02_features.py) and [allowlist](../code/common.py).

| Set | Field | Construction |
|---|---|---|
| F0 | code_module | Anonymized module label, known at entry |
| F0 | season | Final letter B or J of presentation, excluding year |
| F1 | highest_education | Entry attainment as described by the source |
| F1 | lead_log | L(max(0, −r)), early registration lead |
| F1 | exposure | e, number of registered days from day 1 through 28 |
| F2 | click_log | L(C) |
| F2 | active_fraction | Distinct days with activity divided by e |
| F2 | resource_log | L(distinct sites used) |
| F2 | days_since | 28 minus last active day, or 28 with no activity |
| F2 | no_activity | 1 when C = 0 |
| F3 | week1_log_rate to week4_log_rate | L(weekly clicks / max(1, exposed days in that week)), zero for an unexposed week |
| F3 | late_share | Clicks in weeks 3 and 4 divided by D |
| F3 | peak_share | Largest daily count divided by D |
| F3 | gap_fraction | Longest run of inactive exposed days divided by e, including both edges. Equals 1 with no activity |
| F3 | decay_share | Sum of c(d) × 0.5^((28 − d)/7) divided by D, rounded to 10 decimals for modeling |
| F3 | forum_share | forumng clicks / D |
| F3 | quiz_share | quiz and externalquiz clicks / D |
| F3 | content_share | oucontent clicks / D. Remaining categories need not sum to zero |
| F4 | submitted_log | L(count of submissions marked non-banked in the same window) |
| F4 | days_since_submit | 28 minus latest qualifying submission date, otherwise 28 |

The aggregate features already carry timing information. A comparison with F3 estimates the added value of this particular combination of trajectories, gaps and type mix. It cannot isolate a weekly effect. Neither activity nor submissions establish hours of study, learning or a reason for withdrawal.

## Sensitivity and audit fields

- `early` adds `early_log`, L(clicks from registration through day 0), including negative course dates. The primary window never uses these.
- `dedup` recomputes activity with exact duplicates collapsed on E, site, date and count. Other rows on that key are retained.
- `history` adds numeric `num_of_prev_attempts` and `studied_credits`. Their meanings suggest prior attempts and concurrent study load but the file lacks an as-of history. Neither is assumed available for the primary analysis.
- `demographic` adds one-hot age band, gender, declared disability and original area deprivation band. Missing area uses Unknown. The audit groups pairs of adjacent deciles by lower boundary into five 20-point bands. Area is contextual, not individual income. Region never enters the models.
- The main inputs exclude exit dates, final outcomes, prior-file membership, student IDs, scores, deadlines, weights, future aggregates, course length and calendar year. Availability of the recorded non-banked flag by the landmark is an assumption restricted to F4. The recording date of a submission says nothing about when the grade was visible.

See [model cards](ModelCards.md) and [the original protocol](Protocol.md).
