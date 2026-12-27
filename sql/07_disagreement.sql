SELECT Name,Platform,Year_of_Release, gap, User_Count,Critic_Count
FROM releases WHERE gap IS NOT NULL ORDER BY ABS(gap) DESC;
