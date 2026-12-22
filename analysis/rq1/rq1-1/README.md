# RQ1-1｜初期直播熱度

## 研究目的與問題

探討哪些遊戲類型、題材、遊玩模式及視角與較高的初期 Twitch 直播熱度有關。以 m1 平均觀看人數作為初期熱度指標。此處 m1 是首發後下一個日曆月，並非每款遊戲發售後完整 30 天。

## Weka 流程

1. 執行上一層 prepare.py，開啟 RQ1_1_Viewer_Numeric.arff。只保留 m1 平均觀看人數有值的 555 款。未上榜或無可用數值者不補 0。
2. 對 Avg_viewers_m1 使用 Discretize，分成低、中、高三組，原實驗採三組等頻設定。確認 Weka 顯示的切點及各組筆數，設為 Class。先前操作曾重複離散化，重現時請從數值原檔做一次並記錄切點。
3. Select attributes 選 InfoGainAttributeEval 與 Ranker，使用完整訓練資料。分數表示特徵與熱度組別的關聯程度，無法直接判定方向。
4. 查看各特徵 yes/no 與熱度組別的比例，確認方向及樣本數。可用 Preprocess 的分布圖輔助。
5. 若要探索特徵組合，在副本保留 Adventure、MOBA、RPG、Shooter、Strategy 和熱度組別，於 Associate 使用 Apriori。先前設定 confidence 0.4、support 下限 0.1、上限 0.15、delta 0.05，class association rules 開啟，class 為熱度組別。檢查 support、confidence 與基準比例。

## 已記錄結果

InfoGain 前六名如下。數值來自先前 Weka 輸出。

| 特徵 | Information Gain |
|---|---:|
| Indie | 0.027038 |
| Co-operative | 0.020692 |
| Puzzle | 0.019998 |
| Multiplayer | 0.018995 |
| Third person | 0.017805 |
| Virtual reality | 0.016177 |

這些分數偏低，單一特徵對熱度組別的區分能力有限。先前 Apriori 有一條規則為 Adventure=no、MOBA=no、RPG=no、Strategy=no，156 款中 68 款為 B3of3，confidence 約 0.44。這只是特定樣本的組合，不能視為爆紅保證。B3 的實際觀看人數界線須以該次 Weka 切點核對。

## 操作截圖

[查看 Weka 原始截圖索引](screenshots.md)
