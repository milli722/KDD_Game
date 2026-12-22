"""python summarize.py Game_Master.csv output_dir [weka_assignments.csv]
選用的分群檔需含 row_no、igdb_id、Cluster，群號為 C0～C3。
"""
from pathlib import Path
import sys
import pandas as pd

TOP = ["game_modes_Multiplayer", "genres_Adventure", "genres_Sport",
       "themes_Non_fiction", "genres_Indie", "game_modes_Co_operative"]

def main():
    if len(sys.argv) not in (3, 4):
        raise SystemExit(__doc__)
    d = pd.read_csv(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    features = [c for c in d if c.startswith(("genres_", "themes_", "game_modes_", "player_perspectives_"))]
    rows = []
    for c in features:
        yes = d.loc[d[c].eq("yes"), "listed_months_10"]
        no = d.loc[d[c].eq("no"), "listed_months_10"]
        rows.append(dict(attribute=c, yes_n=len(yes), no_n=len(no),
                         missing_n=int(d[c].isna().sum()), yes_mean=yes.mean(),
                         no_mean=no.mean(), mean_difference=yes.mean()-no.mean(),
                         yes_median=yes.median(), no_median=no.median()))
    pd.DataFrame(rows).to_csv(out / "feature_comparison.csv", index=False, encoding="utf-8-sig")
    if len(sys.argv) == 3:
        return
    a = d.loc[d.listed_months_10.gt(0)].reset_index(drop=True)
    assignments = pd.read_csv(sys.argv[3])
    assert len(a) == len(assignments)
    assert list(assignments.row_no) == list(range(1, len(a)+1)), "列號不一致"
    assert list(assignments.igdb_id) == list(a.igdb_id), "IGDB ID 不一致"
    assert set(assignments.Cluster) <= {"C0", "C1", "C2", "C3"}
    a["Cluster"] = assignments.Cluster
    for name, cols in [("Features_Cluster_K4", features), ("Apriori_Top6", TOP)]:
        with (out / (name + ".arff")).open("w", encoding="utf-8") as f:
            f.write("@relation " + name + "\n")
            for col in cols:
                f.write(f"@attribute {col} {{no,yes}}\n")
            f.write("@attribute Cluster {C0,C1,C2,C3}\n@data\n")
            a[cols + ["Cluster"]].to_csv(f, index=False, header=False, na_rep="?")
    rows = []
    for col in features:
        for group, sub in a.groupby("Cluster"):
            yes = int(sub[col].eq("yes").sum())
            no = int(sub[col].eq("no").sum())
            rate = yes/(yes+no) if yes+no else float("nan")
            base = a[col].eq("yes").sum()/a[col].notna().sum() if a[col].notna().sum() else float("nan")
            rows.append(dict(attribute=col, cluster=group, yes=yes, no=no,
                             missing=len(sub)-yes-no, yes_rate=rate, lift=rate/base if base else float("nan")))
    pd.DataFrame(rows).to_csv(out / "cluster_feature_counts.csv", index=False, encoding="utf-8-sig")

if __name__ == "__main__":
    main()
