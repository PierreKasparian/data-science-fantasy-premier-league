# Q4 — Decisions log

Decisions for *"Which cheap players (< £6.0m) play like an expensive star?"* (issue #8).
All items below are implemented in the Q4 workflow.

## Data cut-off (D8)
- Cut-off is **FPL GW 1–19**, i.e. matches played **on or before 24 Dec 2017** (190 fixtures).
- Matches are cut by **date** (`match_date <= 2017-12-24`), **not** by the Wyscout gameweek.
- Only data available up to the cut-off is used for the features and the clustering.

## Players and price (D3, D4, D9)
- **Minimum minutes (D4):** at least **900 FPL minutes** up to the cut-off (`minutes_to_cutoff >= 900`), so per-90 rates are not noise.
- **Per-90 denominator (D9):** FPL minutes up to the cut-off (`minutes_to_cutoff`), **not** Wyscout lineups/substitutions.
- **Cheap definition (D3)** (`price_cutoff`, FPL value in tenths of £m):
  - **DEF:** `price_cutoff < 50` (£5.0m)
  - **MID / FWD:** `price_cutoff < 60` (£6.0m)

## Hand-off table (D10)
- Built by Part A and stored **inside the Q4 workflow**:
  `workflows/q4-cheap-player-lookalikes/data/clustering_input_gw19.csv`
  (191 players + header). It is not in `data/cleaned/`.

## Clustering
- **k-means, one model per position.**
- `k`: **DEF 5, MID 2, FWD 3** (chosen by silhouette coefficient).
- **8 z-scored features:**
  `shots_p90`, `key_passes_p90`, `passes_p90`, `pass_accuracy`,
  `duels_p90`, `duels_won_pct`, `interceptions_p90`, `clearances_p90`.
  - `goals_p90`, `assists_p90`, `shots_on_target_p90` and `yellow_cards_p90`
    stay **raw** and are not used for the clustering.
- **Distance measure: Euclidean on the z-scored features.**
- Evaluation: silhouette coefficient, PCA scatter, and post-cut-off points per 90
  compared across three groups (in-form baseline, model look-alikes, other cheap players).

## Output (B3)
- **Expensive stars** are the **top 20% most expensive players in each position** at the cut-off
  (DEF 16, MID 16, FWD 5), so the star set is size-matched across positions.
- For each expensive star, show the **3 nearest cheap look-alikes from the same position.**
- B3 compares **every cheap player with every expensive star in that position**
  (Cross Joiner #134) and ranks them by **Euclidean distance on the 8 z-scored features**
  (Math Formula #135), keeping `match_rank <= 3` (Rule_based Row Filter #138).
  It does **not** use the k-means clusters: clusters are only used for the profiling
  in Part B1/B2 and for the evaluation plots.
- Cluster profiles are labelled with human-readable names derived from their current profile
  (`Rule Engine #108`); this naming is independent of the look-alike matching.
