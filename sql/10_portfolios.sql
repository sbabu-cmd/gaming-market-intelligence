WITH cells AS (
 SELECT Publisher,Genre,Platform,SUM(Global_Sales) v,COUNT(*) n FROM releases GROUP BY Publisher,Genre,Platform
), totals AS (
 SELECT *,SUM(v) OVER(PARTITION BY Publisher,Genre) g,
 SUM(v) OVER(PARTITION BY Publisher,Platform) p,
 SUM(v) OVER(PARTITION BY Publisher) m FROM cells
)
SELECT Publisher,SUM(n) releases,m,m/(SELECT SUM(Global_Sales) FROM releases) share,
 SUM(v*g)/(m*m) genre_hhi,SUM(v*p)/(m*m) platform_hhi,m/SUM(n) mean_m
FROM totals WHERE Publisher IS NOT NULL GROUP BY Publisher,m ORDER BY m DESC;
