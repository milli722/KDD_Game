# 暫存分析

以下為先前嘗試，暫不作為 RQ1-2 的主要答案。

- Early_Heat：以 m0 平均觀看人數的高熱度門檻建立 High/Other，使用 J48、RandomForest、ZeroR 做 10-fold 交叉驗證。此任務較接近初期熱度分類。855 款中 High 214 款、Other 641 款。J48、RandomForest、ZeroR 準確率分別為 74.04%、74.85%、74.97%。High 的召回率分別為 0.271、0.252、0。模型未超過多數類別基準。
- Early_Heat_Genres、Early_Heat_Trajectories 與 Heat_Paired_Metrics 為先前探索彙總。觀看人數只在可觀察時存在，解讀走勢需核對各期樣本數與配對條件。未上榜不等於零觀看。
- Weka 輸入可由共用主表的 Avg_viewers_m0 與遊戲特徵另行建立。分類前需先明確記錄門檻與排除條件。

## 操作截圖

[查看 Weka 原始截圖索引](screenshots.md)
