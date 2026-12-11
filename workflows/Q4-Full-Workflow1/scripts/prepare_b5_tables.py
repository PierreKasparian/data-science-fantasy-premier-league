#!/usr/bin/env python3
"""Prepare the CSVs that the B5 "Look-alike Explorer" component reads.

The Part B nodes write their outputs to ``data/outputs/<POS>/``.  The B5
component is self-contained (no ports), so it gets its own small,
view-friendly copy of those tables:

* ``pca_<POS>.csv``      - player id, name, the first two PCA dimensions and
  a ``role`` column derived from the look-alike table:
  ``Expensive star`` / ``Cheap look-alike`` / ``Other player``.
* ``lookalikes_all.csv`` - the three closest cheap matches for every expensive
  star, stacked over all positions.

Run this after re-executing the workflow, then execute the component::

    python3 scripts/prepare_b5_tables.py

The component folder is found automatically: the one directory in the
workflow folder named ``B5 Look-alike Explorer (#<id>)``.
"""

from __future__ import annotations

import csv
import glob
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS = os.path.join(ROOT, "data", "outputs")
POSITIONS = ("DEF", "MID", "FWD")

PCA_FIELDS = [
    "wyscout_playerId",
    "name",
    "PCA dimension 0",
    "PCA dimension 1",
    "role",
]
LOOKALIKE_FIELDS = [
    "position",
    "star_player",
    "cheap_player",
    "cheap_price_m",
    "distance",
    "match_rank",
]


def component_data_dir() -> str:
    matches = glob.glob(os.path.join(ROOT, "B5 Look-alike Explorer (#*)"))
    matches = [path for path in matches if os.path.isdir(path)]
    if len(matches) != 1:
        raise SystemExit(
            "expected exactly one 'B5 Look-alike Explorer (#...)' folder, "
            f"found {len(matches)}"
        )
    return os.path.join(matches[0], "data")


def read_csv(path: str) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: str, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    component_data = component_data_dir()
    os.makedirs(component_data, exist_ok=True)
    table_rows: list[dict[str, object]] = []

    for pos in POSITIONS:
        pca = read_csv(os.path.join(OUTPUTS, pos, f"{pos.lower()}_pca_clusters.csv"))
        lookalikes = read_csv(
            os.path.join(OUTPUTS, pos, f"{pos.lower()}_player_lookalikes.csv")
        )

        # The look-alike export uses "(Right)" for the cheap player and
        # "(Right) (#1)" for the expensive star it was matched to.
        cheap_ids = {row["wyscout_playerId (Right)"] for row in lookalikes}
        star_ids = {row["wyscout_playerId (Right) (#1)"] for row in lookalikes}

        pca_rows: list[dict[str, object]] = []
        for row in pca:
            player_id = row["wyscout_playerId"]
            if player_id in star_ids:
                role = "Expensive star"
            elif player_id in cheap_ids:
                role = "Cheap look-alike"
            else:
                role = "Other player"
            pca_rows.append(
                {
                    "wyscout_playerId": player_id,
                    "name": row["name"],
                    "PCA dimension 0": row["PCA dimension 0"],
                    "PCA dimension 1": row["PCA dimension 1"],
                    "role": role,
                }
            )

        write_csv(os.path.join(component_data, f"pca_{pos}.csv"), PCA_FIELDS, pca_rows)

        for row in lookalikes:
            if int(row["match_rank"]) > 3:
                continue
            table_rows.append(
                {
                    "position": pos,
                    "star_player": row["name (Right) (#1)"],
                    "cheap_player": row["name (Right)"],
                    # price_cutoff is in tenths of a million pounds
                    "cheap_price_m": round(float(row["price_cutoff (Right)"]) / 10.0, 1),
                    "distance": round(float(row["distance"]), 3),
                    "match_rank": int(row["match_rank"]),
                }
            )

        counts = {role: 0 for role in ("Expensive star", "Cheap look-alike", "Other player")}
        for row in pca_rows:
            counts[str(row["role"])] += 1
        print(f"{pos}: {len(pca_rows)} players -> {counts}")

    table_rows.sort(
        key=lambda row: (
            POSITIONS.index(str(row["position"])),
            str(row["star_player"]),
            int(row["match_rank"]),
        )
    )
    write_csv(os.path.join(component_data, "lookalikes_all.csv"), LOOKALIKE_FIELDS, table_rows)
    print(f"wrote {len(table_rows)} look-alike rows to {component_data}")


if __name__ == "__main__":
    main()
