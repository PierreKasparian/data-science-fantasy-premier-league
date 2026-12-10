before i go in the workflow: patrik tried some stuff to predict team's clean sheet

features at this time : 
- mean clean sheets of teams, goal for/again of the previous match

baseline : there is 29% of clean sheet = 1 in the dataset. so we have to reach a precision above 0.29 on 1 values for clean sheet, and if possible accuracy above 0.71 so that we are not only better on 1 but also on 0 preds

i tried to go for lineup prediction. Actually i think i did team prediction as well. 
i added some new features : 
- mean shots per match of the opponent team so far in the season (to see how agressive it is)
- mean goal for per match of the team so far in the season
- mean goal against of the current team
- mean save ratio of current team
- is home


difficulties encountered : 
- we use to make means from the future rows instead of the past one which introduced a leak
- we use to do 10 fold cross validation, which introduces a leak as well in time based dataset. instead we used classical train/validation/test split
- we use to use random forest classifier which is not suitable for this task because it use to overfit (too noisy and few data ~500 rows train )
- data preparation : we use to join player based on their current teamid, which was wrong cuz a player can change team mid season.
- sometimes a match at gameweek n-1 can happen after a match at gameweek n, for some reason. So we sorted by matches_no instead of gameweek, in order not to introduce leak in the means. 
- We also decided to drop 5 first weeks cuz means for not accurate enough

on the business understanding, i had trouble have a clear idea of it. At the beginning we use to predict wether the team will have a clean sheet or not based on the result of the previous match (see patrik's workflow). Instead, we edited it so that one row is a match and we have to predict if on this match the team will have a clean sheet. There is no leak cuz the column are based on mean from match n-1. Also, we know in advance if the next match will be at home or not 