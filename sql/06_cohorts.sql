SELECT Year_of_Release,Platform,Genre,COUNT(*) n,SUM(Global_Sales) m,
 SUM(Global_Sales)/SUM(SUM(Global_Sales)) OVER(PARTITION BY Year_of_Release) cohort_share
FROM releases WHERE Year_of_Release IS NOT NULL GROUP BY Year_of_Release,Platform,Genre;
