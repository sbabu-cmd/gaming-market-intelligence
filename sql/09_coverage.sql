SELECT Platform,COUNT(*) n,COUNT(user100) users,COUNT(Critic_Score) critics,COUNT(gap) paired,
 COUNT(User_Count) user_counts,COUNT(Critic_Count) critic_counts,
 SUM(CASE WHEN User_Count>=30 THEN 1 ELSE 0 END) supported
FROM releases GROUP BY Platform ORDER BY n DESC;
