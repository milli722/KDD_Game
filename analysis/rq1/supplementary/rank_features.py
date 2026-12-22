"""python rank_features.py /path/Game_Master.csv /path/output_dir"""
from pathlib import Path
import sys
import pandas as pd

def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    data = pd.read_csv(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    features = [c for c in data if c.startswith(("genres_", "themes_", "game_modes_", "player_perspectives_"))]
    assert len(features) == 56
    for target, filename in [("Avg_viewers_m0", "rq1-1_release_month_rankings.csv"), ("Avg_viewers_m1", "rq1-1_rankings.csv"), ("listed_months_10", "rq1-2_rankings.csv")]:
        rows = []
        for feature in features:
            sub = data[[feature, target]].dropna()
            x = sub[feature].map({"no": 0, "yes": 1})
            assert x.notna().all()
            y = sub[target]
            yes, no = y[x.eq(1)], y[x.eq(0)]
            rows.append(dict(feature=feature, n=len(sub), yes_n=len(yes), no_n=len(no),
                             pearson=x.corr(y), spearman=x.corr(y, method="spearman"),
                             yes_mean=yes.mean(), no_mean=no.mean(),
                             yes_median=yes.median(), no_median=no.median()))
        result = pd.DataFrame(rows)
        result["pearson_rank"] = result.pearson.abs().rank(ascending=False, method="min").astype("Int64")
        result["spearman_rank"] = result.spearman.abs().rank(ascending=False, method="min").astype("Int64")
        result.sort_values(["spearman_rank", "pearson_rank"]).to_csv(out / filename, index=False, encoding="utf-8-sig")

if __name__ == "__main__":
    main()
