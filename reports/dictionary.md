# Data dictionary
CSV blanks are unavailable. SQLite stores text, integer and real values. CSV nullable integers may load as floats. All sales are estimated **millions of units** as at the snapshot. Source order is enforced.

| Field | Type | Meaning |
|---|---|---|
| Name | text | Trimmed title string. Same names can pool remakes, ports and unrelated works. |
| Platform | text | Device code, uppercased with Xbox aliases expanded. |
| Year_of_Release | nullable integer | Release cohort, null outside 1970–2016 or unknown. |
| Genre | text | Primary source category in title case, Role-Playing becomes RPG. |
| Publisher, Developer | text | Supplied organizations, no parent-company rollup. Unknown becomes null. |
| Rating | text | ESRB category where present. |
| NA_Sales, EU_Sales, JP_Sales, Other_Sales | real | North America, Europe, Japan and residual geography. Replaced by region (text NA, EU, JP, Other) and units_m (real) in regional. Preserve literal NA when importing. |
| Global_Sales | real | Source worldwide estimate. Small rounding discrepancies are retained. |
| Critic_Score, User_Score | real | Metacritic aggregates out of 100 and 10. Pending tbd is null. |
| Critic_Count, User_Count | nullable numeric counts | Number of contributing critic and user evaluations. |
| release_id | integer | One-based original record position, stable only for the pinned file. Primary key of releases and foreign key in regional. |
| user100, gap | real | User score × 10 and that result minus critic points. Positive favors users. |
| log_sales | real | Base-10 logarithm of positive global millions. |
| peers, median_m | integer count, real | Size including focal release and median volume for identical genre, platform and known year. SQL 05 uses the lower empirical median, Python interpolates middle values. |
| relative | real | Global volume divided by peer median if at least ten releases. |
| eligible, quadrant | integer flag, text | Valid ratio and score with ≥30 user reviews, then split at 80 points and 1× median. Equality enters upper group. |
| period, gap_bin, release_label | text | Catalog year label, lower edge of five-point interval, title/platform identifier with row number in catalog. |
| local_share, location_quotient | real | Regional genre fraction and fraction divided by pooled genre fraction. Repeated constants at region × genre, use AVG there only. |

## Outputs
- SQL m is summed millions. share is fraction of market, or worldwide for portfolios. benchmark is pooled regional genre fraction. affinity is share/benchmark. cohort_share uses all reported worldwide units of that release year. hhi is 10,000 times sum of squared publisher shares, unknown grouped together. genre_hhi and platform_hhi use squared within-publisher category fractions on 0–1 scale. Larger means greater concentration. mean_m, max_m, median_m and p90_m describe release volumes.
- n, total, releases, paired, users, critics, user_counts, critic_counts, supported, high and flagged are integer row counts for analyzed, available universe, releases, both scores, available scores, available counts, ≥30 user reviews, high ratings and high ratings below ratio cutoff respectively. coverage is n/total. titles and publishers count distinct non-null strings.
- group, field, score and period label sample, variable, score source and date band. In sensitivity, reviews and score are inclusive numeric minima and ratio_lt an exclusive maximum. present is Boolean availability. leader is the highest-volume platform, leader_share and rpg_share are fractions of regional cohort volume. median_year is the median known year.
- avg, mean, mean_gap, p0 through p100 are arithmetic means or indicated percentiles in field units. pearson is raw correlation, spearman and rho use average ranks. lo and hi are bootstrap Pearson limits. All ratios, means, percentiles and associations are real numbers.
- Quality JSON counts missing cells before and after exclusions, duplicates, retained rows and flags. global_m, regional_minus_global_m and max_abs_m are worldwide sum, regional sum minus worldwide, and maximum absolute per-release difference in millions. rounding_differences counts nonzero discrepancies without proving their cause.
