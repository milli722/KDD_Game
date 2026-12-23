"""Extract antecedent -> heat-class rules from the saved Weka FP-Growth outputs.
Run in this directory: python filter_rules.py
Support is joint count / 855, confidence is joint / antecedent count,
and lift is confidence / (285 / 855). No model is rerun.
"""
import csv
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
PAT = re.compile(r"^\s*(\d+)\. \[(.*?)\]:\s*(\d+)\s*==>\s*\[(.*?)\]:\s*(\d+)\s+conf:\(")
N, CLASS_N = 855, 285
for name, target in [("high03", "(2738-inf)"), ("low03", "(-inf-977]"), ("low05", "(-inf-977]")]:
    rows = []
    text = (ROOT / "raw" / f"{name}.txt").read_text(encoding="utf-8-sig")
    for line in text.splitlines():
        m = PAT.match(line)
        if not m:
            continue
        idx, lhs, n, rhs, k = m.groups()
        if rhs != f"Avg_viewers_m0='{target}'" or "Avg_viewers_m0" in lhs:
            continue
        n, k = int(n), int(k)
        rows.append([int(idx), lhs, rhs, n, k, k/N, k/n, (k/n)/(CLASS_N/N)])
    rows.sort(key=lambda row: (-row[-1], -row[4], row[0]))
    def write(filename, rules):
        with (ROOT / filename).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["weka_rule", "antecedent", "consequent", "antecedent_count", "joint_count", "support", "confidence", "lift"])
            w.writerows(rules)
        print(filename, len(rules))
    write(name + "_target_rules.csv", rows)
    if name == "high03":
        write("high05_refiltered_target_rules.csv", [r for r in rows if r[5] >= .05 and r[-1] >= 1.2])
