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
  - **B5:** interactive one-view component `Component (#47)` in the merged workflow `workflows/q4-cheap-player-lookalikes` (Part A and Part B together). The view has a position selector, the PCA map of the selected position with cheap players highlighted, and the star → cheap look-alike table for that position.
    - Each position metanode got two output ports: the player table with the PCA coordinates (third output of B2) and the star → look-alike table (output of B3). Two **Concatenate** nodes stack the three positions and feed the two input ports of the component, so B5 reads the live tables rather than the CSV exports.
    - Inside the component: **Single Selection Widget** (variable `position`: DEF / MID / FWD, re-execution on) → **Row Filter** on `position` → **Rule Engine** (`Price group`: cheap if `price_cutoff` is below 50 for DEF and below 60 for MID/FWD, the D3 thresholds) → **Color Palette Designer** + **Color Designer (Apply)** (colour scheme on `Price group`) → **Scatter Plot** (PCA dimension 0 / 1, coloured by `Price group`). The look-alike table has no position column, so a **Reference Row Filter** keeps the rows whose star (`wyscout_playerId (Right) (#1)`) is among the filtered players. A **Table View** shows star, look-alike, team, price, distance and rank; an Image Writer (Port) saves the scatter to `knime.workflow.data/outputs/pca_cheap_players.png`.
    - Expected sizes: DEF 84 players / 48 look-alike rows, MID 82 / 48, FWD 25 / 15.
    - The layout is still open; see Open items.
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
- **Hand-built B5 component.** The first B5 attempt was a ready-made component folder written directly to disk (`B5 Look-alike Explorer (#39)` plus `scripts/prepare_b5_tables.py`). It was never registered in `workflow.knime` and had no node settings, so KNIME did not show it. I rebuilt B5 in the KNIME UI instead.
- **Outputs from the position metanodes.** The metanodes had only an input port, so B5 could not read their tables. I opened two output ports on each by dragging the outputs of B2 and B3 to the right edge of the metanode.
- **Table View showed only RowIDs.** The Table View displays only the columns selected in its own view settings; it stayed empty until the six columns were selected.
- **No labels on the scatter.** The Scatter Plot cannot write player names on its points and its tooltip shows only the coordinates, so the B5 scatter is for the live view; the report keeps the cluster-coloured PCA maps.
- **Flow variable binding.** Connecting the widget to the Row Filter is not enough; the value field has to be bound to the variable in the Row Filter dialog, otherwise the filter stays on its fixed value.
- **Colour in the Scatter Plot.** The Scatter Plot only accepts colour columns that carry a colour scheme, so `Price group` goes through Color Palette Designer and Color Designer (Apply), the same pair the position metanodes use.

## Decisions

- Full list in `workflows/q4-cheap-player-lookalikes/DECISIONS.md`: D3 cheap thresholds, D4 900 minutes, D8 cut-off, D9 per-90 denominator, D10 hand-off location.
- Important: the look-alike output is from the same **position**, not the same cluster. Clusters are only used for profiling and the report.
- Evaluation is descriptive: small groups (especially FWD) and no significance test.
- B5 reads the live tables from the position metanodes through output ports, not the CSV exports, so it always matches the last run.
- B5 shows one position at a time: each position has its own PCA model, so PCA coordinates of different positions are not comparable.
- The PCA map in B5 highlights cheap players with the D3 price thresholds (DEF < 50, MID/FWD < 60); the clusters are not used in the view.

## Open items

- Confirm the cluster-ID → name mapping with the teammate.
- Finish B5 (`Component (#47)`): arrange the selector, the scatter and the table in the component layout (Layout Editor) so that B5 is one view, and check that the view refreshes when the position changes.
- Remove the leftovers of the hand-built attempt: the empty `B5 Look-alike Explorer (#39)` folder and `scripts/prepare_b5_tables.py`, `scripts/b5-node-entry.txt` in `q4-cheap-player-lookalikes`.
- Update the last paragraph of `docs/q4-report.md`; it still describes the old B5 with three maps side by side.
