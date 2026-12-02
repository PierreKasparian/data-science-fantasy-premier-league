# Modelling foundation (issue #4)

The four question workflows in `workflows/` load and prepare the data for each question. **None of them trains a model yet.** That work belongs to issues #5–#8.

| Workflow | Builds | Output (in `data/cleaned/`) |
| --- | --- | --- |
| `q1-points-next-gameweek` | One row per player × gameweek (FPL 2017/18 + 2018/19), Wyscout match stats, past-only rolling features, target, baseline, splits | `player_gameweek.csv`, `baseline_q1_points.csv` |
| `q2-expected-goals` | One row per Wyscout shot (2017/18) with label, location, body part, shot type, split, baseline | `shots.csv`, `baseline_q2_xg.csv` |
| `q3-clean-sheets` | One row per team × match (2017/18) with past-only form of the team and its opponent, target, baseline, split | `team_match.csv`, `baseline_q3_clean_sheets.csv` |
| `q4-cheap-player-lookalikes` | Loads `player_gameweek.csv` (2017/18), FPL players and the Wyscout mapping | — |

**Run order:** Q1 first, because Q4 reads its output. Q2 and Q3 are independent. The CSV outputs are not committed; re-run the workflows to recreate them.

## Rules applied

- **Wyscout ↔ FPL fixtures are joined on date + home team + away team, not gameweek number.** Gameweek numbers differ between the two sources because of postponed matches and double gameweeks. FPL team ids are mapped to Wyscout team ids through the players in `matching/player_id_mapping.csv`. 98.5% of 2017/18 appearances by mapped players get Wyscout stats, and goals agree with FPL on 99.98% of them.
- **No future data in features.**
  - Q1: a row for gameweek *t* describes data up to and including *t*, and the target is the points in *t + 1*.
  - Q3: a row for a match uses only the team's earlier matches, ordered by date.
- **Double gameweeks** are summed into one player row (`n_fixtures` = 2). A player with no fixture in *t + 1* has an empty target.
- **Wyscout columns are empty, not 0, when no Wyscout match exists** (all of 2018/19, and unmapped players).

## Time-based splits (never random)

| Column | Meaning |
| --- | --- |
| `split_fpl` (Q1) | 2017/18 = `train`, 2018/19 = `test`. Use for FPL-only features. |
| `split_wyscout` (Q1) | 2017/18 rows with target gameweek ≤ 28 = `train`, 29–38 = `test`; 2018/19 = `not_used`. Use when Wyscout features are included. |
| `split` (Q2, Q3) | Wyscout gameweek ≤ 28 = `train`, 29–38 = `test`. |

## Baselines every model must beat

| Question | Baseline | Score on test |
| --- | --- | --- |
| Q1 points next GW | average points over the last 5 GWs | MAE 1.34, RMSE 2.42 (2018/19); MAE 1.25 (2017/18 GW 29–38) |
| Q2 xG | every shot gets the train conversion rate (11.1%) | Brier 0.0993, log loss 0.350 |
| Q3 clean sheets | team's season-to-date clean-sheet rate | Brier 0.213 (base rate 29.5%) |
| Q4 | no target; judge clusters by silhouette and by later points | — |
