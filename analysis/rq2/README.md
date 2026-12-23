# RQ2：發售後熱度走向

**研究問題：** 發售初期的熱度是否與後續熱度及衰退程度有關？

狀態：已有歷史探索，正式配對分析待跑。舊版 [RQ1-2 上榜時間](../rq1/rq1-2/README.md) 是以 listed_months_10 為目標的特徵分析，可作上榜持續性補充，但不能取代初期熱度與後續熱度的關係檢驗。

## 後續實作

- 定義 m0 初期熱度、m1/m3/m6 後續熱度，按同一 IGDB ID 配對，說明各時間點可用資料筆數。
- 只在兩月觀看數已知且 m0 > 0 時計算衰退率 = (m0 − mt)/m0；未上榜無法計算觀看數衰退率，可另外計算後續仍上榜比例。
- Weka 相關與迴歸（ZeroR、LinearRegression、RandomForest）；或以後續仍上榜作分類（ZeroR、J48、RF），一致使用 10-fold。
- 報告 CC、MAE、RMSE 或 F1、Recall、Accuracy；不比較不同樣本直接得出的熱度平均值。畫同批遊戲的配對走向圖。

舊版 [paired metrics](../rq1/archive/RQ1_2_Heat_Paired_Metrics.csv) 為探索檔，正式使用前需核對其定義及樣本。
