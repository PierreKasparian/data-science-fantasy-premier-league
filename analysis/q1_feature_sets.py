"""Compare smaller feature sets for model B.

The KNIME workflow trains model B (same tree settings) on four feature sets:
  C0  all 30 features (the current model B)
  C1  12: the 11 FPL features of the linear-regression branch + wy_shots_last5
  C2  11: those FPL features only
  C3  14: C1 + pts_last3 + ict_index
Validation: train on next GW 2-22, predict next GW 23-28.
Test: train on next GW 2-28 (the usual model B training rows), predict GW 29-38.

The set is chosen on validation 4-4-2 points; test is reported for all sets
so the choice can be checked, not to choose.

Usage: python3 analysis/q1_feature_sets.py
Output: data/results/q1/q1_feature_sets_B.csv
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from q1_score_442 import pick  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "data/results/q1"
SETS = {"C0": 30, "C1": 12, "C2": 11, "C3": 14, "baseline": 0}
OUT = RES / "q1_feature_sets_B.csv"


def score(path):
    rows = []
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            for k in r:
                if k.startswith("pred_") or k in ("element", "next_gw", "minutes_last5", "next_n_fix",
                                                    "target_points_next", "baseline_points_next"):
                    r[k] = float(r[k])
            r["pred_baseline"] = r["baseline_points_next"]
            rows.append(r)
    weeks = defaultdict(list)
    for r in rows:
        if r["next_n_fix"] > 0 and r["minutes_last5"] >= 60:
            weeks[int(r["next_gw"])].append(r)
    res = {}
    for c in SETS:
        key = f"pred_{c}"
        mae = sum(abs(r[key] - r["target_points_next"]) for r in rows) / len(rows)
        pts = 0
        for gw in sorted(weeks):
            xi, cap = pick(weeks[gw], key)
            assert len(xi) == 11
            pts += sum(r["target_points_next"] for r in xi) + cap["target_points_next"]
        res[c] = (mae, pts, len(weeks), len(rows))
    return res


def main():
    out = []
    for split in ("validation", "test"):
        for c, (mae, pts, gws, n) in score(RES / f"q1_feature_sets_B_{split}.csv").items():
            out.append({"split": split, "feature_set": c, "n_features": SETS[c], "rows": n,
                        "gameweeks": gws, "mae": round(mae, 4), "xi_points_442": int(pts)})
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r)


if __name__ == "__main__":
    main()
