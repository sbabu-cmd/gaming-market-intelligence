SELECT region,Platform,SUM(units_m) m,
 SUM(units_m)/SUM(SUM(units_m)) OVER(PARTITION BY region) share
FROM regional JOIN releases USING(release_id)
GROUP BY region,Platform ORDER BY region,m DESC;
