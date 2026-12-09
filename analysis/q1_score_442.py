"""Score the Q1 predictions with the 4-4-2 squad rules used on the
feat/q1-predictions-dashboard branch, so the two Q1 approaches can be
compared on the same terms.

Rules, per predicted gameweek:
- eligible: a fixture next gameweek and minutes_last5 >= 60
- pick a 4-4-2 (1 GK, 4 DEF, 4 MID, 2 FWD) by highest forecast
- the highest forecast in the eleven captains; captain points count twice
- ties go to the lower player ID; no budget or club limit

Each method (model and baseline) picks its own eleven. The score is the
actual points those eleven earned.

Usage: python3 analysis/q1_score_442.py
Output: data/results/q1/q1_score_442.csv
"""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "data/results/q1"
INPUTS = {"A": RES / "q1_test_predictions_A.csv", "B": RES / "q1_test_predictions_B.csv"}
OUT = RES / "q1_score_442.csv"
SHAPE = {"GK": 1, "DEF": 4, "MID": 4, "FWD": 2}
METHODS = {"model": "pred_points_next", "baseline": "baseline_points_next"}


def pick(rows, key):
    ranked = sorted(rows, key=lambda r: (-r[key], r["element"]))
    xi = []
    for pos, n in SHAPE.items():
        xi += [r for r in ranked if r["position"] == pos][:n]
    captain = min(xi, key=lambda r: (-r[key], r["element"]))
    return xi, captain


def main():
    out = []
    for model, path in INPUTS.items():
        weeks = defaultdict(list)
        with open(path, newline="") as fh:
            for r in csv.DictReader(fh):
                for k in ("element", "next_gw", "minutes_last5", "next_n_fix", "target_points_next",
                          "pred_points_next", "baseline_points_next"):
                    r[k] = float(r[k])
                if r["next_n_fix"] > 0 and r["minutes_last5"] >= 60:
                    weeks[(r["season"], int(r["next_gw"]))].append(r)
        for (season, gw), rows in sorted(weeks.items()):
            row = {"model": model, "season": season, "next_gw": gw, "eligible": len(rows)}
            for name, key in METHODS.items():
                xi, cap = pick(rows, key)
                assert len(xi) == 11, (season, gw, name)
                pts = sum(r["target_points_next"] for r in xi)
                row[f"{name}_xi_points"] = pts + cap["target_points_next"]
                row[f"{name}_captain"] = cap["web_name"]
                row[f"{name}_captain_points"] = cap["target_points_next"]
            out.append(row)
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for model in INPUTS:
        rows = [r for r in out if r["model"] == model]
        m = sum(r["model_xi_points"] for r in rows)
        b = sum(r["baseline_xi_points"] for r in rows)
        print(f"model {model}: {len(rows)} GWs, model {m:.0f}, baseline {b:.0f}")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
