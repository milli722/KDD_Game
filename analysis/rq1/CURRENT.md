# RQ1：發售前後熱度變化

**研究問題：** 發售前的熱度與發售當月的熱度是否有關？

**狀態：主要實驗已完成（2026-12-23）。** 本題的舊編號實驗仍保留，不混入以下結果。

## 1. 資料範圍與前處理

以共用主表 Game_Master_v2（1,115 款、289 欄）為起點。舊主表 287 欄完全保留，使用 IGDB ID 從 audit/listed_months.csv 取 offset=-1，新增第 288 欄 m_minus_1（是否上榜）與第 289 欄 Avg_viewers_m_minus_1（平均觀看人數）。[重建程式與欄位字典](../../implementation/python/README.md)。

- m−1 為首發前一個日曆月，m0 為首發日所在日曆月（非發售後完整 30 天）。
- 月榜前 200 名之外的觀看數未知，不補零；發售前一月超出榜單觀察窗的 12 款，上榜狀態亦未知。
- 1,103 款前一月可觀察，其中 63 款上榜、1,040 款未上榜。
- 63 款有發售前觀看數，62 款前後兩月觀看數皆有值。配對檔與 v2 逐筆結果、順序一致；正式觀看數分析使用 62 款，而非全部 1,115 款。
- 原始觀看數模型由相同 62 筆資料的 RQ1_Pre_Post_Paired.arff 執行；新版主表的 Weka 篩選、圖與對數分析皆以相同配對為基礎。

## 2. 觀看數相關分析與敏感性分析（62 筆）

| 觀看數尺度 | 方法 | Pearson r（Weka 顯示） |
|---|---|---:|
| 原始 | CorrelationAttributeEval + Ranker | 0.557 |
| log(1+x) | CorrelationAttributeEval + Ranker | 0.583 |

Class 為 Avg_viewers_m0，使用全資料進行描述性相關分析，而非交叉驗證的預測分數。Python 核對 r 分別為 0.5572223232、0.5825388083。

原始散點受極端熱門遊戲影響，兩軸伸展、大量點集中左下。對兩個觀看數欄都進行 log(1+x) 後，點的分布更清晰，仍有中度正相關，但不能因此認定不存在其他影響因素。

| 原始尺度 | 對數尺度 |
|---|---|
| ![原始觀看數散佈圖](current/screenshots/05_scatter_raw.webp) | ![對數轉換後散佈圖](current/screenshots/08_scatter_log.webp) |

原始散佈圖的篩選畫面尚有 63 列，其中 1 列缺少 m0，沒有形成有效二維點；後續已移除該列，正式配對分析及對數散佈圖均為 62 筆。

## 3. 迴歸模型比較（62 筆）

相同的 m−1 數值輸入、m0 數值目標、10-fold cross-validation，均在原始尺度。

| 模型 | CV 預測相關係數 | MAE | RMSE | RAE | RRSE |
|---|---:|---:|---:|---:|---:|
| ZeroR | -0.3746 | 13708.5485 | 20024.9946 | 100% | 100% |
| LinearRegression | 0.4742 | 13953.5872 | 30423.0394 | 101.7875% | 151.9253% |
| RandomForest | 0.6185 | 10605.4066 | 15544.9291 | 77.3635% | 77.6276% |

- ZeroR 為預測各訓練折平均值的基準；其跨折預測相關係數並非原始變項的相關係數。
- LinearRegression：-S 0 -R 1.0E-8，完整樣本模型為 m0 = 0.4365 × m−1 + 11176.0656。交叉驗證的誤差高於 ZeroR。
- RandomForest：-P 100 -I 100 -num-slots 1 -K 0 -M 1.0 -V 0.001 -S 1；100 棵樹，seed=1，未限制深度。三者之中此模型的 MAE、RMSE 最低，MAE 較基準少約 22.6%。仍只有 62 筆樣本且誤差不小，不能視為高精度預測。
- 對數尺度只補做相關與散佈圖敏感性分析，沒有重跑迴歸或把不同尺度的 MAE、RMSE 直接比較。
- [模型與相關係數數值 CSV](current/results.csv)。

## 4. 發售前後上榜狀態交叉統計（1,103 筆）

| 發售前一月 | 發售當月未上榜 | 發售當月上榜 | 合計 | 發售當月上榜率 |
|---|---:|---:|---:|---:|
| 未上榜 | 251 | 789 | 1040 | 75.87% |
| 已上榜 | 1 | 62 | 63 | 98.41% |
| 合計 | 252 | 851 | 1103 | 77.15% |

兩組比例相差約 22.55 個百分點（先用未四捨五入比例計算）。由不同組的各自分母算比例，不直接比較筆數。以上是從主檔驗算出的四格精確數值；Weka 畫面顯示前一月兩組的合計及依 m0 色彩區分的堆疊分布，並非四格數值的文字輸出。此處是描述性交叉統計，不是 Apriori／FP-Growth 規則挖掘，也未執行假設檢定。

![Weka 上榜分布圖](current/screenshots/10_listing_distribution.webp)

## 5. Weka 可重現操作

每個分析重新開啟未篩選的 Game_Master_v2.arff。

**數值配對與對數分析：**
1. Preprocess → unsupervised.attribute.Remove：attributeIndices=289,124；invertSelection=True。依序留下 m−1、m0。
2. unsupervised.instance.RemoveWithValues：attributeIndex=1、matchMissingValues=True、invertSelection=False、splitPoint=0，63 筆；再設 attributeIndex=2，62 筆。觀看數非負，沒有把缺失補零。
3. Select attributes → CorrelationAttributeEval + Ranker，Class=Avg_viewers_m0，Use full training set；Visualize X=m−1、Y=m0、jitter=0。
4. Classify → ZeroR、LinearRegression、RandomForest；Class=Avg_viewers_m0、10-fold cross-validation。
5. 對數敏感性分析：在 62 筆上選 unsupervised.attribute.MathExpression，expression=log(A+1)、ignoreClass=True、ignoreRange 留空、invertSelection=False；再跑相同相關分析並畫圖。

**上榜狀態分析：**
1. Remove：attributeIndices=288,6、invertSelection=True。
2. RemoveWithValues：attributeIndex=1、matchMissingValues=True、invertSelection=False、splitPoint=0，保留 1,103 筆。
3. NumericToNominal：attributeIndices=first-last；Class=m0，選 m_minus_1，得到堆疊圖。

## 6. 原始證據與重建

- [全部 10 張原始截圖](current/screenshots/)（含中間設定畫面）
- [截圖索引](current/README.md)
- [RQ1 分析輸入重建腳本](current/prepare_rq1.py)：從原版主表及 audit 重建兩欄 ARFF（原尺度、對數尺度、上榜狀態）。這是為了重現第一輪實際跑的配對檔；日後實驗統一從 v2 開始。
- [主表 v2 重建](../../implementation/python/README.md)

## 7. 結論與限制

在同時有發售前與發售當月觀看數的 62 款中，前一月熱度與發售月熱度呈中度正相關，且對數轉換後方向與幅度大致相同。在前月可觀察的 1,103 款中，前月已上榜的遊戲發售當月上榜比例較高。此為觀察性關聯，不代表發售前的直播熱度造成後續熱度，亦不適用於全部市場遊戲；前月已上榜組只有 63 款，榜單選擇偏差與日曆月長度均是限制。

[全部完成與待辦](../PROGRESS.md)
