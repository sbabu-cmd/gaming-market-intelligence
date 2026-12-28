# Tableau Public verification

I opened the [live workbook](https://public.tableau.com/app/profile/sanmita.babu/viz/GamingIntelligence/01Overview_1) in a signed-out browser and used the tab controls to visit Overview, Markets, Reception and Publishers. Each dashboard rendered four charts. The overview displayed 16,715 releases and 11,562 title names. The checks below cover desktop interactions.

# Desktop validation

I opened the packaged workbook in Tableau Desktop Public Edition on macOS and checked all four dashboard views in presentation mode. Tableau showed an upgrade notice for the XML format. The screenshots in assets came from the running application.

| Upper-left selection | Results observed in the other three charts |
|---|---|
| Overview · RPG | 12.38% of 2010–16 cohort units, 1,500 releases across all years, 0.18M median |
| Markets · RPG | 7.517% North America, 7.786% Europe, 2.613× Japanese affinity |
| Reception · RPG | 72.65 critic mean, 49.53% player coverage, 21 flagged releases |
| Publishers · Nintendo | 2.534M average, 0.131 genre concentration, 0.135 platform concentration |

I selected each bar again to clear its filter and used Tableau’s Window menu to move among the dashboards. The highlight actions are configured for hover. These spot checks cover the named selections. They do not establish browser or mobile behavior.

The Python package builder reads back and compares all 22 extract rows with the calculated CSVs. The automated tests check archive membership, schema references, summary totals, region shares, rating coverage and screening counts.

The public version supports comparisons at the genre and publisher level. It omits individual game scatterplots, title drill-downs, arbitrary combinations of year and platform filters, and live review thresholds. The local SQL and notebook support those underlying analyses. The earlier Intelligence.twb was a CSV prototype that Public rejected because it required extracts. Use Gaming Intelligence.twbx.
