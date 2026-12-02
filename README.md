# Data Science – Fantasy Premier League

Links Wyscout event data for the 2017/18 Premier League to Fantasy Premier League (FPL) data, and uses it to answer four FPL questions. Each question is worked on by a team of two:

| Question | Issue | Workflow |
| --- | --- | --- |
| Q1: Which players will score the most points next gameweek? (regression) | #5 | `workflows/q1-points-next-gameweek` |
| Q2: Expected goals: who is unlucky over the last 5 gameweeks? (classification on shots) | #6 | `workflows/q2-expected-goals` |
| Q3: Which teams will keep a clean sheet next gameweek? (classification) | #7 | `workflows/q3-clean-sheets` |
| Q4: Which cheap players (< £6.0m) play like an expensive star? (clustering) | #8 | `workflows/q4-cheap-player-lookalikes` |

## Repository layout

| Path | What it is |
| --- | --- |
| `data/raw/premier-league-2017-18/` | Wyscout 2017/18 data: matches, players, teams, line-ups, substitutions, tags and one events file per match (`events/`). See its `README.md`. |
| `data/raw/fpl/2017-18/`, `data/raw/fpl/2018-19/` | FPL data per season: `players_raw.csv`, `cleaned_players.csv`, `merged_gw.csv` (gameweek level). |
| `data/cleaned/` | Shared modelling tables and baseline scores written by `foundation-modelling-table`. Committed, so you can start without running it. |
| `matching/` | `match_players.py` matches Wyscout players to FPL players. Output: `player_id_mapping.csv`, plus `unmatched.csv` for manual review. |
| `workflows/00-data-quality/` | Data-quality checks and inspection of the raw Wyscout data. |
| `workflows/foundation-modelling-table/` | Builds everything in `data/cleaned/`: player × gameweek table, team × match table, time-based splits and baselines (issue #4). |
| `workflows/q1-…` to `workflows/q4-…` | One workflow per question. Each team works only in its own. |
| `docs/modelling-foundation.md` | How the shared data is built, the splits, the baselines to beat, and **how the teams should work**. Read this first. |
| `Open in KNIME.command` | macOS launcher that opens KNIME with this repo as the workspace. |

## Setup

1. **Install Git LFS before cloning.** The CSVs at the top of `data/raw/premier-league-2017-18/` are stored in LFS:
   ```bash
   git lfs install
   git clone <repo-url>
   ```
   If you cloned without LFS, run `git lfs pull` inside the repo. Don't use GitHub's "Download ZIP", because it does not include LFS files.
2. **Install KNIME 5.12 or newer.** The workflows use nodes from 5.12, so older versions can't open them.

## Opening the workflows in KNIME

A KNIME workflow is a folder (`workflow.knime` plus one subfolder per node). Opening it in Finder, Explorer or GitHub only shows those subfolders. Open it from inside KNIME, with **this repo folder as the KNIME workspace**. The workflows read data through relative paths such as `../../data/raw/...`, which only resolve from there.

- **macOS:** double-click `Open in KNIME.command`. Quit KNIME first if it's running. The first time, macOS may block it: right-click the file, choose **Open**, then **Open** again.
- **Any OS:** in KNIME, open **Settings/Preferences → General → Startup and Shutdown → Workspaces**, tick **Prompt for workspace on startup**, restart KNIME and pick this repo folder.
- **Terminal (macOS):**
  ```bash
  open "/Applications/KNIME 5.12.0.app" --args -data "/path/to/this/repo"
  ```

Then double-click a workflow in the KNIME explorer. On first open KNIME reports *"loaded with warnings – State has changed …"*. This is expected, because workflows are committed without their data. Run **Execute all** (Shift+F7).

## Working rules (summary)

The full version is in `docs/modelling-foundation.md`.

- `foundation-modelling-table` and `data/cleaned/` are **shared and read-only**. Change them only in a dedicated PR, and tell the other teams.
- Each team works on **its own branch**, in **its own `q…` workflow**, and opens **one PR**.
- Use the shared **time-based splits** and compare against the **baseline** for your question. Never use a random split.
- **Reset workflows before saving** so no node data is committed.

## Player matching

```bash
python3 matching/match_players.py
```

Uses only the Python standard library. It matches players within each team by name similarity, with fallback passes for players who changed club and for spelling variants. Each match is then checked against minutes played. FPL 2018/19 ids are linked through FPL's permanent player `code`.
