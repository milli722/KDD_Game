# 數值迴歸（RQ3 輔助）

輸入：RQ1_1_Release_Month_Numeric，855 筆，56 個特徵＋Avg_viewers_m0。Explorer → Classify → Cross-validation；以 5、10、20 folds 比較，模型使用 Weka 預設參數（M5P M=4）及 RF 限制深度的實驗。不要把不同 fold 的差異當成正式顯著性檢定。

[完整實驗數值 CSV](results.csv) · [原始畫面](screenshots/) · [RF 重要性完整排名](rf_importance.csv)

| 模型 | 5-fold CC | 10-fold CC | 20-fold CC |
|---|---:|---:|---:|
| LinearRegression | 0.1614 | 0.1506 | 0.1413 |
| M5P | 0.1847 | 0.2166 | 0.1667 |
| RandomForest 100 trees，不限深度 | 0.3309 | 0.3310 | 0.3468 |
| RandomForest 100 trees，depth=5 | 0.2729 | 0.2342 | 0.2289 |

RF 不限深度 20-fold 在此批測試中 CC 最大、MAE 4421.86、RMSE 10703.85。RF 10-fold 的 RAE 90.52%、RRSE 95.60%。整體預測力有限，不能宣稱高準確預測觀看人數。不同 fold 只是敏感性比較，非獨立測試集。若改參數或選模做正式泛化評估，應使用相同分折及獨立／巢狀驗證。

## RandomForest 重要性

100 trees，attribute-importance=True，seed=1，depth 不限；10-fold 的評估，重要性是 Weka 全訓練集模型平均 impurity decrease（非相關係數，亦不表示正負效果）。前五名 Battle Royale、Tactical、VR、MMO、Warfare。完整 56 項為使用者貼上的 Weka 文字轉錄；相應畫面在 screenshots/。不可把重要性當成「有這特徵就比較熱門」。

截圖依原檔名時間留存；234400、235010、235022 為 M5P，234902、234917、234949 為 LinearRegression，235035–235117 為 RF，235233–235251 為限制深度，235416/235442 為重要性與設定畫面。
