WITH cells AS (
 SELECT region, Genre, SUM(units_m) m FROM regional JOIN releases USING(release_id)
 GROUP BY region,Genre
), mix AS (
 SELECT *, m/SUM(m) OVER(PARTITION BY region) share,
 SUM(m) OVER(PARTITION BY Genre)/SUM(m) OVER() benchmark FROM cells
)
SELECT *, share/benchmark affinity FROM mix ORDER BY region,share DESC;
