# Tableau dashboard build: Game Market Intelligence

## Data connection
Open Tableau Desktop Public Edition. Connect to Text File → `data/regional_sales.csv`.
Set release_id to String, release_year to Number (whole), units_millions to Number (decimal),
and region, platform, genre, title and publisher to dimensions.

## Worksheets
1. **Regional genre affinity:** Rows → genre; Columns → region; Marks → Square.
   Color and Label → SUM(units_millions). Apply Quick Table Calculation → Percent of Total;
   edit Table Calculation, compute using genre (Table Down). Format as percentage with one decimal.
   This is genre share of each market, not a comparison of raw market size. Include absolute units in tooltip.
2. **Platform scale:** Rows → platform; Columns → SUM(units_millions). Sort descending.
   Color → platform or a single teal. Use Top 10 platforms via the platform filter (SUM(units_millions)).
3. **Release cohorts:** Columns → release_year (continuous, whole year); Rows → SUM(units_millions).
   Marks → Line. Exclude null years from this sheet; do not use the name "annual sales",
   because the dataset gives lifetime units by release year rather than calendar-year transactions.
4. **Top games:** Rows → title then platform; Columns → SUM(units_millions); descending bar chart.
   Set a top-ten title filter by SUM(units_millions); tooltip includes genre and publisher.
5. **Observed unit sales:** Marks → Text; Text → SUM(units_millions). Format as millions.
6. **Releases in scope:** Marks → Text; Text → COUNTD(release_id).
   One release can appear in four regions, so COUNT(release_id) would inflate the total.

## Layout
Use a 1250 × 850 fixed dashboard. Background #F5F7FA, text #172B3C; teal #157A86,
muted accent #C17D38. Arrange the two KPI cards at top, genre affinity heatmap
and platform bar chart side by side, and release cohort line and top titles beneath.
Title: **Game Market Intelligence**. Subtitle: *Historical demand across regions and platforms | 2016 dataset snapshot*.

Show region, genre and platform filters (multiple values dropdown) and apply to all
worksheets using this data source. Use only relevant genre categories on the affinity heatmap:
selecting a genre also changes its percentage denominator. Maintain an explicit visible
note that shares are calculated across visible genres.

## Validate and publish
- Clear all filters; the unit KPI should equal the sum of the four region totals from the quality report.
- COUNTD(release_id) should equal retained_releases from the quality report.
- Heatmap shares should sum to approximately 100% per nonempty region when all genres are visible.
- Test region and platform filters; ensure tooltips show units in millions, and labels do not overlap.
- Use File → Save to Tableau Public; sign in to your account. Copy the resulting public view URL.
- Save the workbook locally only if the data's terms allow redistributing the embedded extract; otherwise store a workbook without extract and make the download/reproduction steps explicit.

No claims about retention, engagement, cognitive load, or motivation are warranted by these sales aggregates.
