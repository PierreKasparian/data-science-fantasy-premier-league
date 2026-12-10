"""Score linear regressions for model B's data against the tree models.

The KNIME workflow fits linear regressions (KNIME Linear Regression
Learner) on the same rows as the feature-set experiment:
  L0  all 30 features of model B
  L1  the 11 FPL features of the linear-regression branch + wy_shots_last5
  L2  those 11 FPL features only
Validation: train on next GW 2-22, predict GW 23-28.
Test: train on next GW 2-28, predict GW 29-38.

Linear regression cannot use rows with a missing input. About a fifth of
rows have no Wyscout history, so L0 and L1 have no prediction there.
Those rows fall back to the L2 (FPL only) prediction, so every method
ranks the same players.

The tree results (C0-C3) and the baseline come from
q1_feature_sets_B_*.csv, so all methods are scored on identical rows.

Usage: python3 analysis/q1_linear.py
Output: data/results/q1/q1_linear_B.csv
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from q1_score_442 import pick  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "data/results/q1"
OUT = RES / "q1_linear_B.csv"
METHODS = {"baseline": ("baseline", 0), "C0": ("trees", 30), "C3": ("trees", 14),
           "L0": ("linear", 30), "L1": ("linear", 12), "L2": ("linear", 11)}
NUM = ("element", "next_gw", "minutes_last5", "next_n_fix", "target_points_next", "baseline_points_next")


def load(split):
    key = lambda r: (r["element"], r["next_gw"])
    trees = {key(r): r for r in csv.DictReader(open(RES / f"q1_feature_sets_B_{split}.csv", newline=""))}
    rows, fallback = [], 0
    for r in csv.DictReader(open(RES / f"q1_linear_B_{split}.csv", newline="")):
        t = trees[key(r)]
        r["pred_C0"], r["pred_C3"] = t["pred_C0"], t["pred_C3"]
        if r["pred_L1"] == "":
            fallback += 1
        for c in ("L0", "L1"):
            if r[f"pred_{c}"] == "":
                r[f"pred_{c}"] = r["pred_L2"]
        for k in NUM:
            r[k] = float(r[k])
        r["pred_baseline"] = r["baseline_points_next"]
        for c in METHODS:
            r[f"pred_{c}"] = float(r[f"pred_{c}"])
        rows.append(r)
    assert len(rows) == len(trees)
    return rows, fallback


def main():
    out = []
    for split in ("validation", "test"):
        rows, fallback = load(split)
        weeks = defaultdict(list)
        for r in rows:
            if r["next_n_fix"] > 0 and r["minutes_last5"] >= 60:
                weeks[int(r["next_gw"])].append(r)
        for c, (kind, nf) in METHODS.items():
            k = f"pred_{c}"
            mae = sum(abs(r[k] - r["target_points_next"]) for r in rows) / len(rows)
            pts = 0
            for gw in sorted(weeks):
                xi, cap = pick(weeks[gw], k)
                assert len(xi) == 11
                pts += sum(r["target_points_next"] for r in xi) + cap["target_points_next"]
            out.append({"split": split, "method": c, "model": kind, "n_features": nf, "rows": len(rows),
                        "rows_fpl_fallback": fallback if c in ("L0", "L1") else 0, "gameweeks": len(weeks),
                        "mae": round(mae, 4), "xi_points_442": int(pts)})
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r)


if __name__ == "__main__":
    main()
