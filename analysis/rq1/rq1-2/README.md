# RQ1-2｜直播上榜時間

## 研究目的與問題

探討哪些遊戲特徵與較長的 Twitch 上榜時間有關。以 m0～m9 共十個月份進入前 200 名的月數 listed_months_10 衡量。月數可以不連續，且最多為 10。這個指標無法衡量掉榜後的實際觀看人數。

## 主要分析

1. 執行 prepare.py，開啟 RQ1_2_Listing_Duration.arff，共 1,115 款，將 listed_months_10 設為數值 Class。
2. 在 Select attributes 使用 CorrelationAttributeEval 和 Ranker，依與月數的相關程度排序。Weka 排名分數不能單獨判斷方向。
3. 用 feature_comparison.csv 核對各特徵 yes/no 的樣本數、平均與中位月數。缺值單獨計數。
4. 以下是先前 Weka 排名前六名與分組平均。平均差以 yes 減 no 計算，詳見 CSV。

| 特徵 | 相關分數 | yes 平均月數 | no 平均月數 |
|---|---:|---:|---:|
| Sport | 0.301315 | 4.644 | 2.139 |
| Non-fiction | 0.293445 | 5.525 | 2.186 |
| Multiplayer | 0.234970 | 2.952 | 1.737 |
| Indie | 0.213098 | 1.700 | 2.831 |
| Adventure | 0.208591 | 1.935 | 3.008 |
| Co-operative | 0.158161 | 2.926 | 2.087 |

分組可能重疊。各組數量不同，且這些差異未控制其他因素。結果顯示樣本中 Sport、Non-fiction、Multiplayer 與 Co-operative 的 yes 組平均上榜月數較長，Indie、Adventure 的 yes 組較短。

## 補充探索 K-means 與 Apriori

1. 用 Cluster_Input.arff 的 m0～m9，僅取至少上榜一次的 1,044 款。Weka Cluster 選 SimpleKMeans，seed 10，分別試 K=2、3、4、5。保存各次輸出及逐筆群號。K2.txt 至 K5.txt 為先前輸出。
2. 各 K 的 SSE 分別約 856.30、710.19、521.74、452.24。SSE 隨 K 增加通常會下降。K=4 作為探索分組，各群依序為 387、103、77、477 款。此選擇尚未以輪廓係數或多次隨機種子驗證。
3. 依原始列順序和 IGDB ID 核對群號，再與 56 個特徵合併。以 Cluster 為類別用 InfoGain 排名，前六名為 Multiplayer、Adventure、Sport、Non-fiction、Indie、Co-operative。cluster_feature_counts.csv 為群內各標籤筆數與比例。
4. 先前用上述六個特徵及 Cluster 做 Apriori，confidence 0.5、support 下限 0.03、上限 0.05、delta 0.01，啟用 class association rules。規則解釋群集特徵，需同時檢查支持度、信賴度與該群基準比例。

分群使用完整十個月的結果，適合描述走勢。群號僅為該次分群的編號，不代表固定的熱度等級。此補充分析排除 71 款零上榜月數遊戲，因此與主要分析的樣本不同。

## 重建彙總

在上一層執行 `python summarize.py /path/to/Game_Master.csv ./local_output`。
若有 Weka 匯出的分群結果，可依原始列順序整理成包含 row_no、igdb_id、Cluster 的 CSV，再以第四個參數提供檔案路徑。程式會核對列號與 ID，產生分群特徵表及 Apriori 輸入。不同次分群的群號可能互換，需核對群中心與筆數。

## 操作截圖

[查看 Weka 原始截圖索引](screenshots.md)
