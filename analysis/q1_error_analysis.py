"""Error analysis for the Q1 points-next-gameweek models.

Reads every test prediction written by the Q1 KNIME workflow
(CSV Writers #81 and #83) and breaks the error down by segment:
whether the player played next gameweek, position, price, actual points,
point in the season, double gameweeks and home/away.

For each segment it reports the number of rows, the model's and the
baseline's mean absolute error, the model's bias (mean predicted minus
mean actual points) and the segment's share of the model's total absolute
error.

Usage: python3 analysis/q1_error_analysis.py
Output: data/results/q1/q1_error_analysis.csv
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "data/results/q1"
INPUTS = {"A": RES / "q1_test_predictions_A.csv", "B": RES / "q1_test_predictions_B.csv"}
OUT = RES / "q1_error_analysis.csv"


def minutes_band(r):
    m = r["target_minutes_next"]
    if m == 0:
        return "0 (did not play)"
    return "1-59" if m < 60 else "60+"


def price_band(r):
    v = r["value"] / 10
    if v < 5:
        return "under 5.0m"
    if v < 7:
        return "5.0-6.9m"
    if v < 10:
        return "7.0-9.9m"
    return "10.0m+"


def points_band(r):
    p = r["target_points_next"]
    if p <= 1:
        return "1 or less"
    if p <= 5:
        return "2-5"
    if p <= 9:
        return "6-9"
    return "10+"


SEGMENTS = [
    ("minutes next GW", minutes_band, ["0 (did not play)", "1-59", "60+"]),
    ("position", lambda r: r["position"], ["GK", "DEF", "MID", "FWD"]),
    ("price", price_band, ["under 5.0m", "5.0-6.9m", "7.0-9.9m", "10.0m+"]),
    ("actual points", points_band, ["1 or less", "2-5", "6-9", "10+"]),
    ("season stage", lambda r: "GW 1-3 played" if r["gws_so_far"] <= 3 else "4+ GWs played",
     ["GW 1-3 played", "4+ GWs played"]),
    ("fixtures next GW", lambda r: {0: "blank (0)", 1: "single (1)"}.get(r["next_n_fix"], "double (2)"),
     ["blank (0)", "single (1)", "double (2)"]),
    ("venue next GW", lambda r: "home" if r["next_is_home"] >= 0.5 else "away", ["home", "away"]),
]
NUM = ["value", "target_minutes_next", "target_points_next", "pred_points_next",
       "baseline_points_next", "gws_so_far", "next_is_home", "next_n_fix"]


def load(path):
    rows = []
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            if any(r[k] == "" for k in NUM):
                continue
            for k in NUM:
                r[k] = float(r[k])
            rows.append(r)
    return rows


def stats(rows, total_err):
    n = len(rows)
    err = sum(abs(r["target_points_next"] - r["pred_points_next"]) for r in rows)
    base = sum(abs(r["target_points_next"] - r["baseline_points_next"]) for r in rows)
    bias = sum(r["pred_points_next"] - r["target_points_next"] for r in rows)
    return n, err / n, base / n, bias / n, err / total_err


def main():
    out = []
    for model, path in INPUTS.items():
        rows = load(path)
        total_err = sum(abs(r["target_points_next"] - r["pred_points_next"]) for r in rows)
        groups = [("all", lambda r: "all", ["all"])] + SEGMENTS
        for seg, key, order in groups:
            for g in order:
                sub = [r for r in rows if key(r) == g]
                if not sub:
                    continue
                n, mae, mae_b, bias, share = stats(sub, total_err)
                out.append({"model": model, "segment": seg, "group": g, "rows": n,
                            "share_of_rows": round(n / len(rows), 4),
                            "mae_model": round(mae, 3), "mae_baseline": round(mae_b, 3),
                            "bias_model": round(bias, 3), "share_of_model_error": round(share, 4)})
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(out)} rows)")


if __name__ == "__main__":
    main()
