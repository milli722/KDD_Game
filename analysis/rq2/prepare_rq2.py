"""Reconstruct RQ2 inputs and independent summary checks from Game_Master_v2.csv.

Usage: python prepare_rq2.py /path/to/Game_Master_v2.csv /path/to/output
Requires pandas and numpy. Output inputs contain only selected data; keep them
locally (do not commit master or per-game values). Weka cross-validation is
recorded separately in regression_results.csv, not simulated by this script.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

MONTHS = (0, 1, 3, 6)
VIEW = [f"Avg_viewers_m{i}" for i in MONTHS]
STATUS = ["m1", "m3", "m6"]
GROUPS = ["Low", "Mid", "High"]

def arff(frame, name, types, output):
    with (output / f"{name}.arff").open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"@relation {name}\n\n")
        for col, typ in zip(frame.columns, types):
            fh.write(f"@attribute {col} {typ}\n")
        fh.write("\n@data\n")
        frame.to_csv(fh, index=False, header=False, na_rep="?", lineterminator="\n")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    d = pd.read_csv(args.master, low_memory=False)
    assert d.shape == (1115, 289) and d.igdb_id.is_unique, "Expected Game_Master_v2"
    x = d[VIEW].apply(pd.to_numeric, errors="raise")
    assert x.min().gt(0).all(), "Observed viewers must be positive"
    paired = x.dropna()
    assert len(paired) == 91
    arff(paired, "RQ2_Paired_91", ["numeric"]*4, out)
    arff(paired[[VIEW[0], VIEW[3]]], "RQ2_M0_M6_91", ["numeric"]*2, out)
    raw = paired.iloc[:, 0]
    decay = 100 * (1 - paired.iloc[:, 1:].div(raw, axis=0))
    decay.columns = [f"Decay_m{i}_pct" for i in MONTHS[1:]]
    decay_input = pd.concat([raw, decay], axis=1)
    arff(decay_input, "RQ2_Decay_91", ["numeric"]*4, out)
    paired.corr().to_csv(out/"correlations.csv", float_format="%.6f")
    stats = decay.agg(["mean","median","std","min","max"]).T
    stats.insert(0,"n",len(decay))
    stats["median_relative_heat_pct"] = 100 - stats["median"]
    stats.index.name = "measure"
    stats.to_csv(out/"decay_summary.csv", float_format="%.6f")
    pd.DataFrame({
        "month": MONTHS[1:],
        "n": len(paired),
        "pearson_r_m0_vs_decay": [raw.corr(decay[c]) for c in decay],
    }).to_csv(out/"decay_correlations.csv", index=False, float_format="%.6f")
    cohort = d.loc[x[VIEW[0]].notna(), STATUS].copy()
    assert len(cohort) == 855
    assert cohort.isin([0,1]).all().all(), "Unobservable status must not be treated as 0"
    cohort.insert(0,VIEW[0],x.loc[cohort.index, VIEW[0]])
    arff(cohort, "RQ2_Listing_855", ["numeric"]+["{0,1}"]*3, out)
    # Use Weka's observed cutpoints; do not recompute them on a different cohort.
    cohort.insert(0,"EarlyHeatGroup",pd.cut(cohort[VIEW[0]],[-np.inf,977,2738,np.inf],labels=GROUPS))
    assert cohort["EarlyHeatGroup"].value_counts().reindex(GROUPS).eq(285).all()
    arff(cohort[["EarlyHeatGroup"]+STATUS],"RQ2_Listing_Groups_855",["{Low,Mid,High}"]+["{0,1}"]*3,out)
    rows = []
    for g in GROUPS+["Overall"]:
        sub = cohort if g=="Overall" else cohort[cohort.EarlyHeatGroup.eq(g)]
        for m in STATUS:
            listed = int(sub[m].sum())
            rows.append((g, m, len(sub), listed, len(sub)-listed, listed/len(sub)*100))
    pd.DataFrame(rows,columns=["group","month","n","listed","not_listed","listed_pct"]).to_csv(out/"listing_crosstab.csv",index=False,float_format="%.6f")
    pd.DataFrame({"pair":[f"m0_m{i}" for i in MONTHS[1:]]+["m0_m1_m3_m6_complete"],
                  "n":[x[[VIEW[0],VIEW[k]]].dropna().shape[0] for k in range(1,4)]+[len(paired)]}).to_csv(out/"sample_counts.csv",index=False)

if __name__=="__main__":
    main()
