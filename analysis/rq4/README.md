# RQ4：熱度走向分群

**研究問題：** 遊戲發售後有哪些不同的熱度發展模式？

**狀態：主要實驗完成（2026-12-23）。** 主分析使用實際 Twitch 平均觀看數的相對走向，並保留舊上榜型態分群作補充。主模型為 EM；以下以 Weka 實際輸出與使用者匯出的 RQ4_EM_Clusters.arff 為依據。

## 1. 資料與前處理

- 共用母表 Game_Master_v2：1,115 款通過配對檢查的遊戲。m0 為發售日曆月；m1–m9 為後續月份，並非每款遊戲完整首月。
- Weka Preprocess：Remove（invertSelection=True, 124–133），保留 Avg_viewers_m0–m9。SubsetByExpression：`(ATT1 > 0) and ... and (ATT10 > 0)`（十欄全部大於零才保留），剩 68 款。
- 各連續可觀察月份樣本數：[sample_coverage.csv](sample_coverage.csv)。m0 有 855 款、m0–m1 有 439 款、m0–m3 有 147 款、m0–m6 有 80 款、m0–m9 有 68 款（占 855 款的 7.95%）。未上榜不代表零人觀看；不將缺值補零。
- MathExpression：`log(A/A1)`，invertSelection=True、ignoreRange=2-10、ignoreClass=True（`-E log(A/A1) -V -R 2-10 -unset-class-temporarily`）。保留原始 m0 作分母，將 m1–m9 改成自然對數相對值，最後 Remove 第 1 欄（原始 m0）。
- 每款遊戲的發售月作自身基準，log ratio = ln(V_m / V_0)，0 表示與發售月相同，正值代表成長，負值代表衰退；九欄均無缺值。這能避免原始觀看量巨大的遊戲主導分群，重點是相對發展而非絕對觀看規模。

## 2. SimpleKMeans 比較（Weka）

同一批 68 款、九個 log ratio。Random initialization、EuclideanDistance（-D，不再做 min-max 正規化）、seed=10、maxIterations=500、保留資料順序（-O）、Use training set。K=2、3、4、5。

| K | 群內平方誤差 SSE | 群大小（Weka 群編號順序） | 觀察 |
|---:|---:|---|---|
| 2 | 251.1037 | 41 / 27 | 兩群較粗略 |
| 3 | 244.0918 | 41 / 26 / 1 | 一群只有 1 款 |
| 4 | 176.9879* | 30 / 13 / 1 / 24 | 一群只有 1 款 |
| 5 | 118.6985* | 13 / 18 / 1 / 28 / 8 | 一群只有 1 款 |

* K=4、5 的截圖未顯示 SSE，因此由原始 68 筆 log ratio 及截圖中的群中心重新分配、核對群大小、計算完整精度中心與 SSE；K=2、3 的重算值與 Weka 截圖吻合。並非宣稱 K=4、5 截圖直接顯示此值。[數值及來源](kmeans_results.csv) · [各群中心](kmeans_centroids.csv)。

![K-means SSE comparison](kmeans_sse.png)

SSE 隨 K 增加下降並不代表較多群必然更佳；本次沒有清楚的肘點，且 K=3–5 均有單一遊戲群集，故另用 EM 比較。

## 3. 主模型：EM

Weka EM：`-I 100 -N -1 -X 10 -max -1 -ll-cv 1.0E-6 -ll-iter 1.0E-6 -M 1.0E-6 -K 10 -num-slots 1 -S 10`。模型內部交叉驗證自動選擇 4 群，EM 迭代 26 次，訓練集 log likelihood = -6.48263。四群皆有至少 8 款遊戲。Use training set 是分群結果的呈現方式，不是監督式測試；log likelihood 與 K-means SSE 的單位及意義不同，不作直接比較。

**選擇理由：** 此次 EM 相對分群較細、無單一樣本群、走向可解釋，且群數由內部交叉驗證選出。這不代表已證明 EM 在所有資料或不同種子下必然最佳。

| 群集 | 建議命名 | 實際硬分派樣本 | 占比 | M1 相對熱度 | M3 | M6 | M9 |
|---|---|---:|---:|---:|---:|---:|---:|
| C0 | 後續成長型 | 12 | 17.65% | 205.2 | 138.1 | 145.7 | 124.3 |
| C1 | 緩慢衰退型 | 29 | 42.65% | 95.7 | 52.5 | 55.3 | 43.8 |
| C2 | 快速衰退型 | 19 | 27.94% | 56.2 | 23.7 | 17.3 | 17.3 |
| C3 | 劇烈衰退型 | 8 | 11.76% | 33.3 | 8.9 | 5.3 | 8.4 |

![EM relative heat curves](em_trajectories.png)

群中心折線以 Weka EM 各月份擬合 log mean 轉換為 100 × exp(log mean)，M0=100；指標代表幾何相對熱度，而非算術平均觀看人數。EM 機率模型的群權重與硬分派後的樣本占比略有差異；此表占比使用實際硬分派。C0 群中心發售後第 1 月熱度約為 M0 兩倍，第 9 月仍比 M0 高；C1 緩降後仍保留約 44；C2 前 3 月快速下降，後續約 17–20；C3 初期劇烈下跌，M9 小幅回升但仍只有約 8。這些是群級走向，不代表每款遊戲都完全符合。

[EM 參數（均值、標準差、權重）](em_parameters.csv) · [完整群中心曲線](em_relative_heat.csv) · [依匯出硬分派計算之幾何平均曲線](hard_group_geometric_heat.csv)。

## 4. 對回原遊戲及特徵

以匯出的 Instance_number 0–67 對應依原順序篩選後的主表，逐筆、逐月比較 9 個 log ratio，最大絕對差異 4.9984e-7（Weka 匯出四捨五入至小數第 6 位），68 筆全部一致。直接使用實際 Weka Cluster 標籤，不以重新訓練或推估替代。

在各群內，選與 EM 平均 log 軌跡歐氏距離最近的三款代表遊戲；不代表各群最熱門：

| 群集 | 代表遊戲 |
|---|---|
| C0 | Epic Seven、FIFA 19、FIFA 17 |
| C1 | NBA 2K19、Madden NFL 23、Madden NFL 24 |
| C2 | Super Smash Bros. Ultimate、F1 22、Yu-Gi-Oh! Master Duel |
| C3 | Splatoon 3、Call of Duty: Vanguard、Pokémon Legends: Arceus |

[代表遊戲距離](em_representative_examples.csv) · [56 項特徵×4 群的完整統計](em_feature_distribution.csv)。

![Game feature prevalence heatmap](em_feature_heatmap.png)

特徵分析為分群後描述性比較：yes/（yes+no），缺失不當成 no。每群、每欄保留 yes/no/missing/known 原始計數；56 個二元特徵可能重複出現在一款遊戲中，比例不必加總為 100%。

- 運動類：C1 21/29（72.4%），C0 5/12（41.7%），C2 5/19（26.3%），C3 0/8。
- 射擊類：C2 7/19（36.8%），C3 3/8（37.5%），C1 3/29（10.3%），C0 0/12。
- 多人模式：C0 12/12（100%），C1 28/29（96.6%），C2 18/19（94.7%），C3 5/8（62.5%）。
- C3 冒險類占 5/8（62.5%），但只有 8 款，每一款即改變 12.5 個百分點。
- 這些差異為探索性描述，不能解讀成特徵導致衰退或能預測所有遊戲走向。RQ3 關聯規則仍是熱門遊戲特徵的主要證據。

## 5. 結論與限制

在 m0–m9 均有正觀看數的 68 款遊戲中，EM 辨識出成長、較緩衰退、快速衰退、劇烈衰退四種模式。三種衰退群共 56 款（82.35%），緩慢衰退群最大；觀察結果支持發售後熱度並非單一固定走勢。注意 Twitch 資料僅收錄每月前 200 名；完整十個月樣本本身是持續被觀察的少數遊戲，存在選擇／存活偏差。這四群不能推廣為全體 855 或 1,115 款遊戲的真實比例，更不能將未上榜視為零觀看。

## 6. Weka 原始截圖與重建

| 截圖 | 說明 |
|---|---|
| [01](screenshots/01_complete_positive_filter.webp) | SubsetByExpression 前處理設定 |
| [02](screenshots/02_kmeans_k2.webp) | K=2 |
| [03](screenshots/03_kmeans_k3.webp) | K=3 |
| [04](screenshots/04_kmeans_k4.webp) | K=4 |
| [05](screenshots/05_kmeans_k5.webp) | K=5 |
| [06](screenshots/06_em_parameters_1.webp) | EM 選群與參數（前半） |
| [07](screenshots/07_em_parameters_2.webp) | EM 參數（後半）、樣本數和 log likelihood |
| [08](screenshots/08_em_visualize_instance_m1.webp) | 初始視覺化：樣本編號 vs M1 |
| [09](screenshots/09_em_visualize_m1_m9.webp) | M1 vs M9，顏色代表 EM 群集 |

主圖採群中心折線圖；散佈圖只展示兩個特徵，重疊屬正常情況，不能代替全九維分群結果。

[重建及核對程式](summarize.py)：本地保留 Game_Master_v2.csv、Game_Key.csv、RQ4_EM_Clusters.arff 後執行：

```bash
python summarize.py Game_Master_v2.csv Game_Key.csv RQ4_EM_Clusters.arff ./rq4_results
```

依照既有資料管理方式，GitHub 不上傳完整主表、逐遊戲分群檔或 Weka 輸入 ARFF；保留實驗截圖、摘要數據、代表例、公式、圖表及可重現程式。

## 7. 歷史補充：上榜型態探索（0/1）

舊 [K-means 實驗與完整截圖](../rq1/rq1-2/README.md)，1,044 款發售後十個月內至少上榜一次的遊戲，m0–m9 為 0/1 上榜指標。EuclideanDistance、seed 10、maxIterations 500。

| K | SSE | 群大小（依 Weka 群編號） |
|---:|---:|---|
| 2 | 856.3047 | 909 / 135 |
| 3 | 710.1916 | 796 / 104 / 144 |
| 4 | 521.7418 | 387 / 103 / 77 / 477 |
| 5 | 452.2448 | 387 / 102 / 76 / 412 / 67 |

K=4 群中心例如 C1 幾乎全程上榜、C3 主要 m0 上榜、C0 m1 上榜後快速下降、C2 前幾月上榜比例高而後下降。群中心為上榜比例，不是觀眾數。原始結果含 K2–K5 文本與群別特徵分布。

