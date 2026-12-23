"""Build RQ1 inputs from the unchanged Game_Master directory.
Usage: python prepare_rq1.py /path/to/Game_Master /path/to/output
Requires pandas and numpy.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

def arff(d, name, types, out):
    with (out / (name + ".arff")).open("w", encoding="utf-8", newline="") as f:
        f.write(f"@relation {name}\n\n")
        for c,t in zip(d.columns, types):
            f.write(f"@attribute {c} {t}\n")
        f.write("\n@data\n")
        d.to_csv(f, index=False, header=False, na_rep="?", lineterminator="\n")

def main():
    root, out = map(Path, sys.argv[1:3])
    out.mkdir(parents=True, exist_ok=True)
    master = pd.read_csv(root / "Game_Master.csv")
    audit = pd.read_csv(root / "audit" / "listed_months.csv")
    key = pd.read_csv(root / "Game_Key.csv")
    assert len(master)==1115 and master.igdb_id.is_unique
    assert not audit.duplicated(["review_igdb_id","offset"]).any()
    prev = audit.loc[audit.offset.eq(-1), ["review_igdb_id","Avg_viewers","conflict"]].rename(columns={"Avg_viewers":"Avg_viewers_m_minus_1","conflict":"pre_conflict"})
    cols = ["igdb_id","release_year","release_month","release_day","m0","Avg_viewers_m0"]
    d = master[cols].merge(prev, left_on="igdb_id", right_on="review_igdb_id", how="left", validate="1:1")
    # Jan 2016 releases have no observable pre-release month.
    d["pre_observed"] = (d.release_year * 12 + d.release_month) > (2016 * 12 + 1)
    assert d.pre_observed.sum()==1103
    assert d.pre_conflict.eq(0).sum()==63 and not d.pre_conflict.eq(1).any()
    pair = d.loc[d.Avg_viewers_m_minus_1.notna() & d.Avg_viewers_m0.notna()].copy()
    assert len(pair)==62
    vals = ["Avg_viewers_m_minus_1","Avg_viewers_m0"]
    raw = pair[vals].astype(int)
    arff(raw, "RQ1_Pre_Post_Paired", ["numeric","numeric"], out)
    log = np.log1p(raw).round(10).rename(columns={v:"log1p_"+v for v in vals})
    arff(log, "RQ1_Pre_Post_Log", ["numeric","numeric"], out)
    # Binary listing is observable for 1103, not a substitute for missing viewer numbers.
    obs = d.loc[d.pre_observed].copy()
    assert obs.m0.isin([0,1]).all()
    listing = pd.DataFrame({"listed_m_minus_1":np.where(obs.review_igdb_id.notna(),"yes","no"),"listed_m0":np.where(obs.m0.eq(1),"yes","no")})
    arff(listing, "RQ1_Pre_Post_Listing", ["{no,yes}","{no,yes}"], out)
    names = key[["review_igdb_id","name","first_release_date"]].rename(columns={"review_igdb_id":"igdb_id"})
    ids = pair[["igdb_id"]+vals].merge(names,on="igdb_id",validate="1:1")
    ids.insert(0,"weka_row",range(1,len(ids)+1))
    ids.to_csv(out/"RQ1_Paired_Row_Key.csv",index=False,encoding="utf-8-sig")
    print("Paired: ",len(pair), "raw Pearson r",raw.corr().iloc[0,1], "log Pearson r",log.corr().iloc[0,1])
    print("Listing:\n", pd.crosstab(listing.listed_m_minus_1,listing.listed_m0))
    print("pair max:",ids.sort_values(vals[0],ascending=False).head(3).to_string(index=False))
    print("Pre only:",d.loc[d.review_igdb_id.notna() & d.m0.eq(0),["igdb_id","Avg_viewers_m_minus_1"]])
if __name__=="__main__":
    main()
