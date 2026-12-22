# Weka 補充排名

已實際以 Weka 3.9.7 執行 CorrelationAttributeEval 與 ReliefFAttributeEval，搭配 Ranker。每次以全部資料評估，ReliefF 使用全部樣本、10 個鄰居及等權重。

| 檔名前綴 | 目標 | 樣本 |
|---|---|---:|
| release | Avg_viewers_m0，首發當月平均觀眾 | 855 |
| next | Avg_viewers_m1，首發後下一日曆月平均觀眾 | 555 |
| duration | listed_months_10，m0～m9 上榜總月數 | 1115 |

輸出文字保留 56 個特徵的排名。Correlation 的 Weka 分數需搭配 [Python 方向與中位數](../supplementary/README.md) 解讀。ReliefF 衡量特徵對區分鄰近樣本的貢獻，分數不表示熱度升降方向。兩種評估方式可能產生不同排名。

觀看人數缺值沒有補零。這兩個熱度目標只涵蓋有可用觀看數值的遊戲。上榜月數可不連續。結果為探索性關聯。

## 重跑

需 Java、Python、pandas，以及 Weka 和其相依套件。將本目錄放在 analysis/rq1/weka 下，與上一層 prepare.py 搭配執行。

```bash
python run_weka.py /path/Game_Master.csv /path/weka.jar ./local_output
```

若使用多個 jar，可將第二個參數設為含萬用字元的 Java classpath，例如 `/path/lib/*`。不同 Weka 版本或資料列順序可能影響結果。輸入會在 local_output/local_input 產生。

## Explorer 截圖

[查看 RQ1-1 發售當月排名截圖](screenshots/README.md)
