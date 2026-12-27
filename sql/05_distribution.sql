WITH ranked AS (
 SELECT Genre,Global_Sales, CUME_DIST() OVER(PARTITION BY Genre ORDER BY Global_Sales) p FROM releases
)
SELECT Genre, COUNT(*) n, AVG(Global_Sales) mean_m,
 MIN(CASE WHEN p>=0.5 THEN Global_Sales END) median_m,
 MIN(CASE WHEN p>=0.9 THEN Global_Sales END) p90_m,MAX(Global_Sales) max_m
FROM ranked GROUP BY Genre;
