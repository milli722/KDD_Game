"""由 data/processed 產生 Weka 輸入。用法: make_inputs.py <隊友repo> <輸出夾>
直接呼叫隊友 scripts/04_mining 的函式，樣本、標籤、特徵與切分因此和 analysis.md 相同。"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
repo, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path.insert(0, str(repo / "scripts/04_mining"))
from samples import read
import classify_data as cd, classify_models as cm, clustering as cl

def arff(path, relation, df, nominal):
    q = lambda v: "'" + str(v).replace("'", "\\'") + "'"
    lines = [f"@relation {relation}", ""]
    for c in df:
        lines.append(f"@attribute {c} " + ("{" + ",".join(map(q, nominal[c])) + "}" if c in nominal else "numeric"))
    lines += ["", "@data"]
    for row in df.itertuples(index=False):
        lines.append(",".join("?" if pd.isna(v) else q(v) if c in nominal else repr(float(v)) if float(v) % 1 else str(int(v)) for c, v in zip(df, row)))
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")

games, panel = read("games"), read("panel_monthly")
# 分類：analysis.md 設計
g = cd.sample(games); y = cd.label(panel, g.index, 6); part = cd.split(g)
cls = y.map({0: "no", 1: "yes"})
for version, cutoff in cd.CUTOFFS.items():
    feats = cd.features(g, cutoff, {})
    data = cd.table(g, panel, feats, cutoff, "zero")
    nb, sizes = cm._nb_matrix(data, [f for f in feats if f.in_naive_bayes], part == "train")
    nbnom = {c: list(range(s)) for c, s in zip(nb, sizes)}
    for p in ("train", "test"):
        m = part == p
        arff(out / f"{version}_{p}.arff", f"{version}_{p}", data[m].assign(persistent=cls[m]),
             {"game_type": sorted(data.game_type.unique()), "persistent": ["no", "yes"]})
        arff(out / f"{version}_nb_{p}.arff", f"{version}_nb_{p}", nb[m].assign(persistent=cls[m]),
             nbnom | {"persistent": ["no", "yes"]})
    print(version, len(feats), "features; NB", nb.shape[1], part.value_counts().to_dict(), y.groupby(part).sum().to_dict())
# 組員版 (75 特徵)：原檔與只留完整 13 個月的 388 款
import shutil
for p in ("train", "test"):
    shutil.copy(repo / f"results/weka_{p}.arff", out / f"team_{p}430.arff" if p == "test" else out / "team_train.arff")
rows = games[(games.early_top200 == 1)]; yr = pd.to_datetime(rows.twitch_release_date).dt.year
rows = rows[yr.between(2021, 2023)]
txt = (out / "team_test430.arff").read_text(encoding="utf-8").splitlines(); i = txt.index("@data")
body = [t for t in txt[i + 1:] if t]; assert len(body) == len(rows) == 430
keep = [t for t, k in zip(body, rows.twitch_months_observed == 13) if k]
(out / "team_test388.arff").write_text("\n".join(txt[:i + 1] + keep) + "\n", encoding="utf-8", newline="\n")
print("team test388:", len(keep), "yes:", sum(t.endswith("'yes'") for t in keep))
# 分群
v = cl.inputs(panel, 10); n = cl.months_listed(v); main = v[n >= 2]
arff(out / "kmeans_m0_m9.arff", "heat_kmeans_m0_m9", main, {})
lng = cl.inputs(panel, 13); lng = lng.loc[lng.index.intersection(main.index)]
arff(out / "kmeans_m0_m12.arff", "heat_kmeans_m0_m12", lng, {})
pd.DataFrame({"igdb_id": main.index}).to_csv(out / "kmeans_ids.csv", index=False)
pd.DataFrame({"igdb_id": lng.index}).to_csv(out / "kmeans13_ids.csv", index=False)
print("kmeans", main.shape, lng.shape)
