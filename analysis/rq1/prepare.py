"""從共用 Game_Master.csv 產生 Weka 輸入。python prepare.py /path/Game_Master.csv /path/output"""
from pathlib import Path
import sys
import pandas as pd

def arff(frame, path, numeric=(), nominal_values=None):
    nominal_values = nominal_values or {}
    with path.open("w", encoding="utf-8", newline="") as f:
        f.write("@relation " + path.stem + "\n")
        for col in frame:
            typ = "numeric" if col in numeric else "{" + ",".join(nominal_values.get(col, ["no","yes"])) + "}"
            f.write(f"@attribute {col} {typ}\n")
        f.write("@data\n")
        frame.to_csv(f, index=False, header=False, na_rep="?", lineterminator="\n")

def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    d = pd.read_csv(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    features = [c for c in d.columns if c.startswith(("genres_", "themes_", "game_modes_", "player_perspectives_"))]
    assert len(features) == 56, f"預期 56 個特徵，實際 {len(features)}"
    for c in features:
        assert set(d[c].dropna().unique()) <= {"yes", "no"}, c
    # m1 有可用的觀看人數，才可分析初期熱度。缺失值不補 0。
    release = d.loc[d.Avg_viewers_m0.notna(), features + ["Avg_viewers_m0"]]
    assert len(release) == 855, "發售當月樣本數與主表版本不同"
    a = d.loc[d.Avg_viewers_m1.notna(), features + ["Avg_viewers_m1"]]
    b = d[features + ["listed_months_10"]]
    months = [f"m{i}" for i in range(10)]
    c = d.loc[d.listed_months_10.gt(0), months]
    assert len(a) == 555 and len(b) == 1115 and len(c) == 1044, "主表版本或篩選條件不同"
    arff(release, out / "RQ1_1_Release_Month_Numeric.arff", ["Avg_viewers_m0"])
    arff(a, out / "RQ1_1_Viewer_Numeric.arff", ["Avg_viewers_m1"])
    arff(b, out / "RQ1_2_Listing_Duration.arff", ["listed_months_10"])
    arff(c, out / "Cluster_Input.arff", months)
    for name, mask in [("rq1-1-m0", d.Avg_viewers_m0.notna()), ("rq1-1", d.Avg_viewers_m1.notna()), ("rq1-2", d.listed_months_10.gt(0))]:
        keys = d.loc[mask, ["igdb_id"]].copy()
        keys.insert(0, "row_no", range(1, len(keys) + 1))
        keys.to_csv(out / (name + "_row_key.csv"), index=False)
    print("已產生 Weka 輸入及對照表", out)

if __name__ == "__main__":
    main()
