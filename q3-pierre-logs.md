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

---

we also use to have mean shot per opponent but it made it more complex to know which goalkeepers and defenders were better because the results were related to opponent as well. As it did not add a lot of improvement and made the business question answering more complex, we chose to drop this column. 

---

Using a concrete baseline of **$N = 100$ matches** (**$29$ actual positives** with a clean sheet and **$71$ actual negatives** without a clean sheet), the metrics rely on the four confusion matrix outcomes: $\text{TP}$ (True Positives), $\text{TN}$ (True Negatives), $\text{FP}$ (False Positives), and $\text{FN}$ (False Negatives).

$$\text{Accuracy} = \frac{\text{TP} + \text{TN}}{N} \qquad \text{Precision} = \frac{\text{TP}}{\text{TP} + \text{FP}} \qquad \text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}}$$

### 1. Majority Baseline (always predicts `0`)

The model never predicts a clean sheet ($\hat{y} = 0$ for all 100 matches):

*   $\text{TP} = 0$ and $\text{FP} = 0$ (no positive predictions made)
*   $\text{FN} = 29$ (all 29 actual clean sheets are missed)
*   $\text{TN} = 71$ (all 71 matches without a clean sheet are correctly classified as `0`)

**Calculations:**
*   **Accuracy:** $\frac{0 + 71}{100} = 0.71 = \mathbf{71.0\%}$
*   **Recall (class `1`):** $\frac{0}{0 + 29} = \frac{0}{29} = \mathbf{0}$
*   **Precision (class `1`):** $\frac{0}{0 + 0} = \frac{0}{0}$ — indeterminate form, set by convention to **$\mathbf{0}$** (the `zero_division=0` parameter in `scikit-learn`).

---

### 2. Stratified Random Baseline (predicts `1` 29% of the time)

The model draws predictions at random independently of the actual outcome, matching the original class distribution ($P(\hat{y}=1) = 0.29$ and $P(\hat{y}=0) = 0.71$). In expectation across 100 matches:

*   $\text{TP} = 29 \times 0.29 = 8.41$
*   $\text{FN} = 29 \times 0.71 = 20.59$
*   $\text{FP} = 71 \times 0.29 = 20.59$
*   $\text{TN} = 71 \times 0.71 = 50.41$

**Calculations:**
*   **Accuracy:**
    $$\frac{8.41 + 50.41}{100} = \frac{58.82}{100} \approx \mathbf{58.8\%}$$
*   **Precision (class `1`):**
    $$\frac{8.41}{8.41 + 20.59} = \frac{8.41}{29} = \mathbf{0.29}$$
    *(The denominator $8.41 + 20.59 = 29$ simply represents the 29 total positive predictions made.)*
*   **Recall (class `1`):**
    $$\frac{8.41}{8.41 + 20.59} = \frac{8.41}{29} = \mathbf{0.29}$$
    *(The denominator $8.41 + 20.59 = 29$ represents the 29 actual clean sheets in the dataset.)*
