# Q4 work log — Cihan

Informal notes on the Q4 part of the project, in the same spirit as the Q3 log. It is based on the branch history and on `workflows/q4-cheap-player-lookalikes/DECISIONS.md`, not on the formal report.

## Business understanding

- Question (issue #8): which cheap players (< £6.0m) play like an expensive star?
- The goal is a shortlist: for a star you like, show cheap players with a similar statistical profile in the same position.
- Two parts: Part A builds the player table and the hand-off; Part B does the clustering, the look-alike matching and the view. I own Part B.

## Data and features (Part A, team branch)

- Cut-off: FPL gameweeks 1–19, matches on or before 24 Dec 2017 (190 fixtures).
- 191 outfield players with at least 900 FPL minutes up to the cut-off: 84 DEF, 82 MID, 25 FWD.
- Cheap flags: DEF price < 50, MID/FWD price < 60 (tenths of £m).
- Part A commits on the team branch: `84c60c93` (readers, FPL table, cut-off, event counts), `921c97ee` (join FPL and Wyscout, drop goalkeepers, 900 minutes, cheap flags), `1889ab6e` (per-90 stats and ratios, `clustering_input_gw19.csv`), `89ed75d9` (read cleaned Wyscout from `data/cleaned`).
- I kept Part A as on the team branch (`0b57a230`); my changes only touch Part B.

## What I built (Part B)

- The model is split into B1–B4 inside three position metanodes (DEF, MID, FWD).
  - **B1:** k-means sweep `k = 2..8` per position, silhouette coefficient, a PCA scatter per k and a "best k" plot.
  - **B2:** cluster profiles (mean of the 8 z-scored features; raw means for goals, assists, shots on target and yellow cards) plus readable cluster names.
  - **B3:** star → cheap look-alike matching: cross join within position, Euclidean distance on the 8 z-scores, rank, top 3, self-matches removed.
  - **B4:** post-cut-off evaluation (box plot and summary table of points per 90 by group), with three groups: model look-alikes, in-form baseline and other cheap players.
- Chosen k: DEF 5, MID 2, FWD 3.
- Expensive stars: the top 20% most expensive players per position (16 DEF, 16 MID, 5 FWD).
- Writers write to `knime.workflow.data/outputs/<POS>/`.

## Difficulties / things I fixed

- **Absolute paths.** CSV readers used absolute paths, which do not travel between machines. Switched to workflow-relative paths (`51a00008`, `7d2c2d40`).
- **k-means reproducibility.** The final k-means had to be bound to the chosen k variable; the DEF model also needed a fixed seed and iteration count so the clusters (and their names) do not change between runs (`74bb10e1`).
- **Silhouette.** Added the silhouette coefficient to compare k values instead of choosing k by eye (`7d2c2d40`).
- **Cluster profiles.** The first GroupBy mixed z-scores and raw values. Changed B2 so the 8 clustering features use z-score means and goals/assists/shots on target/yellow cards stay raw (`b4cf8382`).
- **Cluster names and PCA legends.** Names did not match the centroid profiles on the first pass; renamed them after reading the profile table, and fixed the PCA legends (`fc683585`, `c9961dcd`, `9daaed19`).
- **FWD k=7 scatter bug.** The forward k=7 scatter plot had a bug; fixed and reran the workflow (`42631732`).
- **DEF cheap line.** The DEF cheap threshold in B3 was not the intended D3 value; fixed it to price < 50, while MID/FWD use < 60 (`912517e5`).
- **Duplicate workflow and stale outputs.** An old `workflows/KNIME_project` (an earlier copy of Part B) and a repo-root `outputs/` (stale CSVs and PNGs) were still in the repo. Deleted them (`41445692`); writers now use the workflow data area.
- **Workflow rename.** `q4-b0-local-test-0512` → `q4-cheap-player-lookalikes-model` (`ac21c6c9`).
- **Rebase / Part A.** Rebasing onto the team branch brought Part A changes into my branch. I reset the Part A folders to the team version so the PR only touches Part B (`0b57a230`).
- **Cluster-ID mapping.** The teammate's cluster IDs looked inverted compared with the actual centroid profiles. I did not apply their names blindly; this still needs a confirmation.

## Decisions

- Full list in `workflows/q4-cheap-player-lookalikes/DECISIONS.md`: D3 cheap thresholds, D4 900 minutes, D8 cut-off, D9 per-90 denominator, D10 hand-off location.
- Important: the look-alike output is from the same **position**, not the same cluster. Clusters are only used for profiling and the report.
- Evaluation is descriptive: small groups (especially FWD) and no significance test.

## Open items

- Confirm the cluster-ID → name mapping with the teammate.
- Integrate the metanodes into Part A (move them and wire to `Column Resorter #32`) — depends on who owns that change.
- Add nodes that save the best model per position (in progress).
- Write the Q4 method/results paragraphs (`docs/q4-report.md`, ~800 words).
