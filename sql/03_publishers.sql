WITH cells AS (
 SELECT region,Publisher,SUM(units_m) m FROM regional JOIN releases USING(release_id)
 GROUP BY region,Publisher
), mix AS (
 SELECT *,m/SUM(m) OVER(PARTITION BY region) share FROM cells
)
SELECT *,10000*SUM(share*share) OVER(PARTITION BY region) hhi
FROM mix ORDER BY region,m DESC;
