SELECT Name,Platform,Year_of_Release,Genre,user100,User_Count,Global_Sales,median_m,relative,peers
FROM releases WHERE eligible=1 AND user100>=80 AND relative<1 ORDER BY relative,User_Count DESC;
