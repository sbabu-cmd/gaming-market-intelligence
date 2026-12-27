SELECT Name, COUNT(*) releases, SUM(Global_Sales) m
FROM releases GROUP BY Name ORDER BY m DESC LIMIT 50;
