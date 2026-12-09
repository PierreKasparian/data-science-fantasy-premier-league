"""Gain-based feature importance for the Q1 Gradient Boosted Trees models.

Reads the PMML files written by the Q1 KNIME workflow (PMML Writer #68 and #70)
and sums, per feature, the reduction in squared error of every split in every
tree: SSE(parent) - SSE(left) - SSE(right). KNIME stores each node's SSE in a
`sumSquaredDeviation` extension. Importance is reported as a share of the total.

This is measured on the training data the trees were grown on.

Usage: python3 analysis/q1_feature_importance.py
Output: data/results/q1/q1_feature_importance.csv
"""
import csv
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = {
    "A": ROOT / "data/results/q1/models/q1_model_A.pmml",
    "B": ROOT / "data/results/q1/models/q1_model_B.pmml",
}
OUT = ROOT / "data/results/q1/q1_feature_importance.csv"
NS = "{http://www.dmg.org/PMML-4_2}"


def sse(node):
    for ext in node.findall(NS + "Extension"):
        if ext.get("name") == "sumSquaredDeviation":
            return float(ext.get("value"))
    raise ValueError("node without sumSquaredDeviation")


def split_field(child):
    for tag in ("SimplePredicate", "SimpleSetPredicate"):
        p = child.find(".//" + NS + tag)
        if p is not None:
            return p.get("field")
    raise ValueError("child without predicate")


def importance(path):
    gain, splits = defaultdict(float), defaultdict(int)
    root = ET.parse(path).getroot()
    for tree in root.iter(NS + "TreeModel"):
        for node in tree.iter(NS + "Node"):
            kids = node.findall(NS + "Node")
            if not kids:
                continue
            field = split_field(kids[0])
            gain[field] += sse(node) - sum(sse(k) for k in kids)
            splits[field] += 1
    total = sum(gain.values())
    return {f: (gain[f] / total, splits[f]) for f in gain}


def main():
    rows = []
    for model, path in MODELS.items():
        imp = importance(path)
        for rank, (f, (share, n)) in enumerate(sorted(imp.items(), key=lambda x: -x[1][0]), 1):
            rows.append({"model": model, "rank": rank, "feature": f,
                         "gain_share": round(share, 4), "splits": n})
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["model", "rank", "feature", "gain_share", "splits"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
