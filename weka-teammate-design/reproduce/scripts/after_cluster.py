"""分群穩定性、和 Python 結果比較，並產生 Apriori 輸入。用法: after_cluster.py <隊友repo> <組員zip夾> <inputs> <outputs>"""
import sys, itertools
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import adjusted_rand_score as ari
repo, team, inp, out = map(Path, sys.argv[1:5])
sys.path.insert(0, str(repo / "scripts/04_mining"))
from samples import read
from make_inputs_arff import arff
games = read("games").set_index("igdb_id").sort_index()
runs = {}
for l in (out / "stage1_results.txt").read_text().splitlines():
    if l[:2] in ("KM", "EM"):
        a, tag, k, s, score, lab = l.split(",")
        runs.setdefault((a, tag, int(k)), {})[int(s)] = (float(score), np.array(lab.split(), int))
ids = pd.read_csv(inp / "kmeans_ids.csv").igdb_id; ids13 = pd.read_csv(inp / "kmeans13_ids.csv").igdb_id
grp = pd.read_csv(repo / "results/clustering/groups.csv", encoding="utf-8-sig").set_index("igdb_id")
L = grp.months_listed_0_9
def order(lab, idx):
    lab = pd.Series(lab, index=idx); o = L[idx].groupby(lab).mean().sort_values().index
    return lab.map({c: i for i, c in enumerate(o)})
rows = []; best = {}
for (a, tag, k), r in sorted(runs.items()):
    ag = [ari(r[i][1], r[j][1]) for i, j in itertools.combinations(r, 2)]
    s = (min if a == "KM" else max)(r, key=lambda i: r[i][0]); best[a, tag, k] = r[s][1]
    rows.append(dict(method=a, version=tag, k=k, seeds=len(r), ari_mean=np.mean(ag), ari_min=np.min(ag), best_seed=s, best_score=r[s][0], seed1_score=r[1][0], sizes_best="/".join(map(str, sorted(np.bincount(r[s][1]), reverse=True)))))
t = pd.DataFrame(rows); t.to_csv(out / "kmeans_stability.csv", index=False); print(t.to_string())
main = order(best["KM", "m0_m9", 3], ids)
s1 = order(runs["KM", "m0_m9", 3][1][1], ids); print("seed1 == best seed:", (s1 == main).all())
NAMES = ["short_lived", "multi_month", "high_share"]
py = grp.group[ids].map({"短暫上榜": 0, "多月在榜": 1, "高占比常駐": 2})
for n, o in (("python sklearn", py), ("weka EM k3", order(best["EM", "m0_m9", 3], ids)), ("weka min-max", order(best["KM", "norm", 3], ids))):
    print(n, "same", round((o == main).mean(), 3), "ARI", round(ari(o, main), 3))
o13 = order(best["KM", "m0_m12", 3], ids13); m = main[ids13]; print("13mo same", round((o13 == m).mean(), 3), "ARI", round(ari(o13, m), 3))
print(pd.crosstab(py, main))
g = pd.Series(np.where(L == 0, "no_month_0_to_9", "one_month"), index=L.index); g[ids] = [NAMES[i] for i in main]
tm = pd.read_csv(team / "weka_heat_groups.csv", encoding="utf-8-sig").set_index("igdb_id").heat_group
print("vs teammate weka groups identical:", (tm.reindex(g.index) == g).all(), g.value_counts().to_dict())
pd.DataFrame({"name": games.name, "heat_group": g}).to_csv(out / "heat_groups.csv", encoding="utf-8-sig")
p = pd.read_csv(repo / "data/processed/panel_monthly.csv", encoding="utf-8-sig"); p["g"] = p.igdb_id.map(g)
b = p[p.month_offset == 9].groupby("g").in_top200.mean(); print(pd.DataFrame({"n": g.value_counts(), "median_months": L.groupby(g).median(), "m9_listed": b}))
flags = [c for c in games if c.startswith(("genre_", "theme_", "mode_", "perspective_"))]
F = games[flags].eq(1).replace({True: "yes", False: None}).astype(object).where(games[flags].eq(1))
for t_, (h, lo, hi) in {"zero": (games.hypes.fillna(0), 0, 4), "missing": (games.hypes, 2, 9)}.items():
    lev = pd.Series(np.select([h <= lo, h <= hi, h > hi], ["low", "medium", "high"], default=None), index=games.index, dtype=object)
    d = F.assign(hypes_level=lev, heat_group=g); print(t_, lev.value_counts(dropna=False).to_dict(), d.shape)
    arff(inp / f"apriori_{t_}.arff", f"heat_apriori_hypes_{t_}", d, {c: ["yes"] for c in flags} | {"hypes_level": ["low", "medium", "high"], "heat_group": ["no_month_0_to_9", "one_month", *NAMES]})
