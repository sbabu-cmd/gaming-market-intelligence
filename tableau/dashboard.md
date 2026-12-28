# Tableau Public Edition • build and acceptance plan

Intelligence.twb is an experimental XML draft. Its 16 base views have structural tests only. Everything below involving Desktop, actions, presentation polish or publication remains pending. If Desktop rejects the draft, start a new workbook with the same CSVs. Save a local copy before making changes. Use Data → Edit Connection for any unresolved path under data/processed. Set encoding UTF-8, comma delimiter, headers on. Verify NA is text and not null.

## Model and controls
For the finished version use **one logical data source**. Connect catalog.csv, drag markets.csv alongside it on the logical canvas, relate release_id to release_id one to many. Do not physically join. Hide repeated catalog attributes on markets. Use catalog dimensions except region. Use catalog for global cards and review plots, markets for geography. The draft uses separate connections and static summaries. Replace leaders, 03_publishers and shortlist views with live calculations below for coordinated filtering.

Create integer parameters Minimum reviews (30), High score (80), and string parameter Lens (Units, Share, Affinity). Create these calculated fields one at a time.

| Name | Formula |
|---|---|
| User coverage | COUNT([user100])/COUNTD([release_id]) |
| Critic coverage | COUNT([Critic_Score])/COUNTD([release_id]) |
| Market mix | SUM([units_m]) / MIN({ FIXED [region] : SUM([units_m]) }) |
| Reference mix | MIN({ FIXED [Genre] : SUM([units_m]) }) / MIN({ FIXED : SUM([units_m]) }) |
| Lens value | CASE [Lens] WHEN 'Units' THEN SUM([units_m]) WHEN 'Share' THEN [Market mix] ELSE [Market mix]/[Reference mix] END |
| Screen | IF ISNULL([relative]) OR ISNULL([user100]) OR IFNULL([User_Count],0)<[Minimum reviews] THEN 'Insufficient' ELSE (IF [user100]>=[High score] THEN 'High' ELSE 'Lower' END) + (IF [relative]<1 THEN ' / below' ELSE ' / at or above' END) END |
| Portfolio fraction | SUM([Global_Sales])/WINDOW_SUM(SUM([Global_Sales])) |
| HHI | WINDOW_SUM([Portfolio fraction]^2) |

Show year as range, Genre, Platform, Publisher and region as searchable multi-selects. Apply to all relevant sheets using this source. Leave null years included initially. Add year and platform to context for mix calculations. Keep Genre, Publisher and region outside context to retain baseline denominators. Label publisher-filtered affinity as contribution against the full genre benchmark. Region selects sales columns only. Global KPIs and review samples stay global because each release has four rows including zeros. Keep peer medians fixed at ingestion.

## Layout and shelves
Use a 1360 × 860 tiled canvas, 24 px margins, 16 px gutters, navy #0D1929, panels #152B40, white #F2F7FC, teal #40D6BE and amber #FFBF60 for flags. Use 24 pt titles, 12 pt labels, short axis titles with units, no gridlines. Reserve 64 px for navigation and 64 for filters. Use Fit Width and scroll long tables.

1. **Executive**. Add text cards for SUM(Global_Sales), COUNTD(Name), COUNTD(release_id), COUNTD(Publisher), AVG(user100) and AVG(Critic_Score) with coverage in subtitles. Use descending bars by Genre and Platform, top 8 by units. Plot region against SUM(units_m) and continuous Year_of_Release against SUM(Global_Sales) as a line excluding null years only here. Caption the difference between reported and regional totals. Include a fixed full-snapshot note on the RPG result.
2. **Regional**. Put region across and Genre down on square marks. Use Market mix on colour and label. Duplicate with Lens value, default Affinity, diverging around 1 with numeric labels. Below, use Platform and Publisher on separate rows against region with Market mix. For market HHI use Publisher on Detail, compute WINDOW_SUM([Market mix]^2)*10000 across publishers within region, keep FIRST()=0 by table calculation and include unknown. Set full-market HHI sheet to ignore Publisher and Genre. Tooltip should show region, category, millions, local %, pooled %, and ratio on genre cells.
3. **Reception**. Columns Critic_Score, rows user100, release_label on Detail, Screen on colour at 40% opacity. Duplicate using user100 and log_sales. Exclude null axes. Add gap bins of width 5 from numeric gap, count distinct releases, exclude null gaps. Replace static shortlist with Screen = High / below, sorted ascending relative. Add genre table with median Global_Sales, both score averages, rated counts and coverage. Tooltip with title, platform, year, review counts, scores, cohort size, median and ratio. Keep missing records in coverage denominators.
4. **Strategy**. Publisher rows, global units as percent of grand total across publishers. Show top 12 using a rank table filter after calculating shares. Create stacked genre and platform bars using Portfolio fraction computed across category restarting each publisher. Add HHI labels and mean and median sales per release. Use the executive brief as fixed, dated callouts.

## Actions and QA
Add four Navigation objects per dashboard targeting the corresponding tabs. Dashboard → Actions → Filter on Select, map Genre from genre bars to platform and trend, Publisher from share to portfolio, release_id from scatter to detail. Clear selection shows all. Highlight Platform on hover across compatible views. Insert Lens and selected filters in titles via Edit Title → Insert. Show Revert on toolbar, test after multiple selections.

Confirm fresh totals against reports/quality.json. JP RPG must show 27.40% and 2.61×, JP HHI 1520.19. Verify all four regions together give 8913.15M and global stays 8917.39M. Check 7015 paired marks before overlap and 129 flags, then 86 with 50 reviews. Test no-data filters, clearing, tooltips, navigation, colour contrast, and reopened extract. Capture four PNGs into assets only after verification. Do not upload underlying rows without redistribution rights. Once cleared, save to Tableau Public and inspect the signed-out link, repeat tests and add the URL to README.
