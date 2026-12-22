# RQ1 補充排名｜不使用 InfoGain

沿用共用主表，對 56 個遊戲特徵分別計算 Pearson 與 Spearman 相關。完整結果見 rq1-1_rankings.csv、rq1-1_release_month_rankings.csv、rq1-2_rankings.csv。這些數值由 Python 計算，並非 Weka 輸出。

- RQ1-1 使用 Avg_viewers_m1 有數值的 555 款。m1 是 IGDB 首發後下一個日曆月，未上榜或缺值不填 0。
- RQ1-2 使用全部 1,115 款的 listed_months_10，包含 71 款在 m0～m9 未上榜的遊戲。月數不一定連續。
- 每個特徵以 yes=1、no=0，逐特徵排除缺值。依相關係數絕對值排序，保留正負號。各特徵樣本數可能不同。
- Pearson 衡量線性關聯，容易受極端觀看數影響。Spearman 使用秩，適合補充觀察排序關聯。兩者都不證明因果。
- Weka CorrelationAttributeEval 會以平均或眾數補缺值，因此分數可能與此處不同。這裡採逐特徵排除缺值。
- 排名屬探索性，尚未做多重比較校正或控制其他特徵。稀少特徵應檢查樣本數。

## 重建

```bash
python -m pip install pandas scipy
python rank_features.py /path/to/Game_Master.csv ./local_output
```

## Weka 補充操作

1. 依上一層 prepare.py 產生 RQ1_1_Viewer_Numeric.arff 與 RQ1_2_Listing_Duration.arff。
2. 在 Select attributes 設定數值 Class，選 CorrelationAttributeEval + Ranker，保存輸出。
3. 可再試 ReliefFAttributeEval + Ranker 比較排名，記錄設定與結果。ReliefF 分數不直接表示正負方向。
4. 核對 yes/no 的中位數、平均及筆數。不要僅憑排名推論某類型一定爆紅或能維持熱度。

## 發售當月敏感度比較

另以 Avg_viewers_m0 的 855 款計算排名，存於 rq1-1_release_month_rankings.csv。若研究問題指發售當月，m0 更貼近該定義。m0 與 m1 的可觀察遊戲不同，兩份排名差異可能同時來自時間與樣本組成。
