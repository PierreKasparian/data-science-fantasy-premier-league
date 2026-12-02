# Modelling foundation (issue #4)

`workflows/foundation-modelling-table` prepares the shared modelling data. The four question workflows only **load** data: they contain no features, models or answers. That work belongs to issues #5–#8.

**Run order:** `foundation-modelling-table` first, then any of Q1–Q4. The CSV outputs in `data/cleaned/` are not committed; re-run the foundation workflow to recreate them.

| Workflow | Contents |
| --- | --- |
| `foundation-modelling-table` | Builds the tables, splits and baselines below |
| `q1-points-next-gameweek` | Loads `player_gameweek.csv`, `baseline_q1_points.csv` |
| `q2-expected-goals` | Loads raw Wyscout events, matches, players, tags and `baseline_q2_xg.csv` |
| `q3-clean-sheets` | Loads `team_match.csv`, `baseline_q3_clean_sheets.csv`, raw matches and teams |
| `q4-cheap-player-lookalikes` | Loads `player_gameweek.csv`, FPL 2017/18 players and the Wyscout mapping |

## Foundation outputs (`data/cleaned/`)

| File | Rows | Contents |
| --- | --- | --- |
| `player_gameweek.csv` | 42,931 | One row per player × gameweek, both FPL seasons. FPL stats, Wyscout match stats (2017/18), past-only rolling features (last 3 / last 5 / season), `target_points_next`, `baseline_points_next`, `split_fpl`, `split_wyscout` |
| `team_match.csv` | 760 | One row per team × match, 2017/18. Goals, `clean_sheet`, `baseline_cs_prob`, `split` |
| `baseline_q1_points.csv`, `baseline_q2_xg.csv`, `baseline_q3_clean_sheets.csv` | — | Baseline scores per split |

## Rules applied

- **Wyscout ↔ FPL fixtures are joined on date + home team + away team, not gameweek number.** Gameweek numbers differ between the two sources because of postponed matches and double gameweeks. FPL team ids are mapped to Wyscout team ids through the players in `matching/player_id_mapping.csv`. 98.5% of 2017/18 appearances by mapped players get Wyscout stats, and goals agree with FPL on 99.98% of them.
- **No future data in features.**
  - Player table: a row for gameweek *t* describes data up to and including *t*, and the target is the points in *t + 1*.
  - Team table: the baseline uses only the team's earlier matches, ordered by date.
- **Double gameweeks** are summed into one player row (`n_fixtures` = 2). A player with no fixture in *t + 1* has an empty target.
- **Wyscout columns are empty, not 0, when no Wyscout match exists** (all of 2018/19, and unmapped players).

## Time-based splits (never random)

| Column | Meaning |
| --- | --- |
| `split_fpl` | 2017/18 = `train`, 2018/19 = `test`. Use for FPL-only features. |
| `split_wyscout` | 2017/18 rows with target gameweek ≤ 28 = `train`, 29–38 = `test`; 2018/19 = `not_used`. Use when Wyscout features are included. |
| `split` (team table, Q2 shots) | Wyscout gameweek ≤ 28 = `train`, 29–38 = `test`. |

## Baselines every model must beat

| Question | Baseline | Score on test |
| --- | --- | --- |
| Q1 points next GW | average points over the last 5 GWs | MAE 1.34, RMSE 2.42 (2018/19); MAE 1.25 (2017/18 GW 29–38) |
| Q2 xG | every shot gets the train conversion rate (11.1%) | Brier 0.0993, log loss 0.350 |
| Q3 clean sheets | team's season-to-date clean-sheet rate | Brier 0.213 (base rate 29.5%) |
| Q4 | no target; judge clusters by silhouette and by later points | — |
