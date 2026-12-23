# RQ3：熱門遊戲特徵

**研究問題：** 哪些遊戲類型、主題、模式及特徵組合容易出現在熱門遊戲中？

以 FP-Growth 關聯規則為主要方法；數值迴歸、分類、特徵排序是輔助，用來比較模型及確認僅靠遊戲特徵能解釋多少熱度差異。

## 共用資料

- 來自同一 Game_Master（1,115 × 287），篩選 Avg_viewers_m0 非缺失的 855 款；56 個 IGDB 二元特徵（22 類型、21 主題、6 模式、7 視角）加上熱度目標，合計 57 欄。保留缺失標記，未上榜不是 0。
- m0 為發售日曆月，不是固定 30 天。結論適用於該月有觀看數的榜單遊戲，不能推廣至所有發售遊戲。
- 數值迴歸以 Avg_viewers_m0 為目標；分類／關聯規則把相同樣本依等頻離散化分成 3 組，各 285 款：低 ≤ 977；中 > 977 且 ≤ 2738；高 > 2738。分界已在共用主表核對。

## 實驗紀錄

| 階段 | 方法 | 結果 |
|---|---|---|
| 特徵排序 | CorrelationAttributeEval、ReliefF | [舊版 Weka 原始輸出與截圖](../rq1/weka/README.md) |
| [數值迴歸](regression/README.md) | LinearRegression、M5P、RandomForest | RF 20-fold CC 0.3468，MAE 4,421.86；預測力有限 |
| [熱度分類](classification/README.md) | ZeroR、J48、NaiveBayes、RandomForest | RF 300 trees、10-fold Accuracy 47.84%，基準約 33% |
| [關聯規則](association/README.md) | Apriori（探索）、FP-Growth | 高熱門 3%／低熱門 3% 與 5%；共同 5% 篩選比較 |

- [原始數值迴歸截圖](regression/screenshots/)
- [原始分類截圖（含 Word 內嵌 15 張）](classification/screenshots/)
- [原始關聯規則截圖](association/screenshots/) · [四份文字輸出](association/raw/)

## 建議報告的主結果

以同一支持度 5% 與 lift ≥1.2 比較高、低熱門規則。第三人稱＋開放世界、第三人稱＋射擊、第三人稱＋RPG 在高熱度組較常出現；冒險＋益智、益智、單人＋益智、冒險＋獨立遊戲在低熱度組較常出現。這些是條件式關聯，並非造成熱門或冷門的因果關係。數值與分類模型的分數有限，不以模型的重要性排名推論方向或因果。

原始資料與舊版實驗留存位置不變。新 RQ3 的輸入可以從 [prepare_inputs.py](prepare_inputs.py) 由共用主表重建，並與 Weka 的等頻切點核對。
