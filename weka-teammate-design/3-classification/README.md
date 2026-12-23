# 3. 分類預測（J48、RandomForest、NaiveBayes）

[← 回總覽](../README.md)

## 在做什麼

只看遊戲發售初期的資料，**預測它之後會不會持續熱門**。

- **持續熱門（`yes`）**：發售後第 4–12 月中，至少 6 個月在 Twitch 前 200 名。
- 預測兩次：**第 1 個月結束時**（69 個特徵）和**第 3 個月結束時**（79 個特徵）。多等兩個月，資訊比較多。

## 怎麼做

用舊遊戲訓練，用新遊戲測試，模擬「拿過去預測未來」：

| 資料 | 發售時間 | 款數 | 持續熱門 |
|---|---|---:|---:|
| 訓練集 | 2016–2019 | 620 | 85 |
| 不使用 | 2020 | 130 | 16 |
| 測試集 | 2021-01 至 2023-09 | 388 | 42 |

2020 年空下來，是為了避免訓練遊戲的「第 12 個月」和測試期重疊。在 Weka 裡選 `Supplied test set`。

![輸入資料](images/month1_0_preprocess.png)
*Preprocess：訓練集 620 款，69 個特徵＋1 個答案欄*

| 模型 | 白話 |
|---|---|
| J48 | 一棵決策樹，規則看得懂 |
| RandomForest | 500 棵樹投票，通常較準，但看不到單一規則 |
| NaiveBayes | 用機率計算。數值先依訓練集切成低／中／高 |

持續熱門的遊戲只占約 11%，所以每個模型再跑一次**類別平衡**（`ClassBalancer`）：讓少數的 `yes` 在訓練時更受重視，測試集不變。

## 指標怎麼看

全部猜「不會熱門」也有 89.2% 的 Accuracy，所以**不能只看 Accuracy**，要看 `yes` 那一列：

- **Precision**：模型說會熱門的，有幾成真的熱門。
- **Recall**：真的熱門的，有幾成被抓到。
- **ROC**：分辨能力，0.5 是亂猜，1 是完美。
- **PRC**：適合 `yes` 很少的情況，這裡亂猜約是 0.108。

## 結果

| 預測時點 | 模型 | 平衡 | Accuracy | Precision | Recall | ROC | PRC | TP／FP／FN／TN | 截圖 |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| 第 1 個月 | J48 | 無 | 91.0% | 0.600 | 0.500 | 0.786 | 0.432 | 21／14／21／332 | [圖](images/month1_J48.png) |
| 第 1 個月 | RandomForest | 無 | 93.6% | 0.793 | 0.548 | 0.936 | 0.765 | 23／6／19／340 | [圖](images/month1_RF.png) |
| 第 1 個月 | NaiveBayes | 無 | 80.2% | 0.345 | 0.929 | 0.931 | 0.649 | 39／74／3／272 | [圖](images/month1_NB.png) |
| 第 1 個月 | J48 | 有 | 85.6% | 0.397 | 0.643 | 0.779 | 0.418 | 27／41／15／305 | [圖](images/month1_J48_balanced.png) |
| 第 1 個月 | RandomForest | 有 | 92.5% | 0.627 | 0.762 | 0.942 | 0.780 | 32／19／10／327 | [圖](images/month1_RF_balanced.png) |
| 第 1 個月 | NaiveBayes | 有 | 78.1% | 0.322 | 0.929 | 0.929 | 0.647 | 39／82／3／264 | [圖](images/month1_NB_balanced.png) |
| 第 3 個月 | J48 | 無 | 94.3% | 0.727 | 0.762 | 0.817 | 0.606 | 32／12／10／334 | [圖](images/month3_J48.png) |
| 第 3 個月 | RandomForest | 無 | 95.1% | 0.780 | 0.762 | 0.984 | 0.877 | 32／9／10／337 | [圖](images/month3_RF.png) |
| 第 3 個月 | NaiveBayes | 無 | 92.8% | 0.603 | 0.976 | 0.988 | 0.907 | 41／27／1／319 | [圖](images/month3_NB.png) |
| 第 3 個月 | J48 | 有 | 95.4% | 0.722 | 0.929 | 0.950 | 0.772 | 39／15／3／331 | [圖](images/month3_J48_balanced.png) |
| 第 3 個月 | RandomForest | 有 | 95.6% | 0.736 | 0.929 | 0.985 | 0.883 | 39／14／3／332 | [圖](images/month3_RF_balanced.png) |
| 第 3 個月 | NaiveBayes | 有 | 92.5% | 0.594 | 0.976 | 0.988 | 0.908 | 41／28／1／318 | [圖](images/month3_NB_balanced.png) |

TP＝猜中熱門，FP＝誤報，FN＝漏掉，TN＝猜中不熱門。

### 第 1 個月：RandomForest

![第 1 個月 RandomForest](images/month1_RF.png)
*看最下面的 Confusion Matrix：42 款熱門中抓到 23 款，誤報 6 款*

![ROC 曲線](images/month1_RF_ROC.png)
*曲線越靠近左上角越好，ROC 面積 0.936*

### 第 3 個月：NaiveBayes

![第 3 個月 NaiveBayes](images/month3_NB.png)
*42 款熱門抓到 41 款，只漏 1 款，但誤報 27 款*

### 決策樹：規則長什麼樣子

想找比較好講解的簡化版樹圖，看[報告用視覺化圖](../6-visualize/README.md)。

![第 1 個月決策樹](images/month1_J48_tree.png)
*第 1 個月。先看第 0 月的最高／平均觀看人數（`peak_ratio_m0`）：大於 16.3 幾乎都不會持續熱門。小於 16.3 的，再看第 1 月頻道數占比是否超過 0.4%*

![第 3 個月決策樹](images/month3_J48_tree.png)
*第 3 個月。第一刀就是「第 3 個月還在不在榜」：不在榜的 480 款裡，只有 2 款後來持續熱門*

葉節點 `no (480.0/2.0)` 的意思是：訓練集中有 480 款走到這裡、判定為 no，其中 2 款判錯。

## 對照隊友

對照的是 [analysis.md「分類模型」](https://github.com/willy1236/dm-final-game-popularity/blob/main/docs/analysis.md#分類模型)（Python）。樣本、標籤、特徵和切分都直接用他的程式產生。

| 模型 | 比較 |
|---|---|
| NaiveBayes | 四組混淆矩陣**完全相同** |
| RandomForest | 方向相同，數字略有差異（第 1 個月：他抓到 26 款、誤報 11 款；我是 23 款、6 款），因為兩套軟體處理缺值的方式不同 |
| 決策樹 | 他用 CART，Weka 的 J48 是 C4.5，演算法不同，樹的形狀也不同 |

他文件中的「PR 下面積」和 Weka 的 PRC 算法略有不同，不要直接混在同一張表。

### 換一種決策樹，結果差不多

J48 簡化版（`minNumObj=10`）和隊友的 CART，用同一份資料、同樣 69 個特徵，都在第 1 個月結束時預測：

| | J48 簡化版（Weka） | CART（隊友 Python） |
|---|---|---|
| 切分依據 | Gain Ratio | Gini |
| 第一刀 | 首月最高÷平均觀看 16.3 倍 | 第 1 個月頻道占比 0.4% |
| 也用到 | 頻道占比 0.4%、多人模式、8.3 倍 | 8.4 倍、16.5 倍 |
| Precision | 0.587（猜 46 款，對 27 款） | 0.565（猜 46 款，對 26 款） |
| Recall | 0.643（42 款抓到 27 款） | 0.619（42 款抓到 26 款） |
| Accuracy | 91% | 91% |

兩棵樹第一刀不同，但都選到**頻道占比**和**最高÷平均觀看**，切點也接近，表示這兩個指標不是只靠一種演算法得到的。全部猜「不會」也有 89% 的 Accuracy，所以要看 Precision 和 Recall。

![J48 簡化版結果](images/month1_J48_simple.png)
*J48 簡化版的 Weka 畫面。樹圖見[報告用視覺化圖](../6-visualize/README.md#第-1-個月)，CART 樹圖見[隊友的 decision_trees.png](https://github.com/willy1236/dm-final-game-popularity/blob/main/results/classification/decision_trees.png)*

## 小結

- **發售第 1 個月就有不錯的預測力**：RandomForest 的 PRC 是 0.765，亂猜約 0.108。
- **等到第 3 個月更準**：RandomForest 的 PRC 升到 0.877，NaiveBayes 是 0.907。
- **怎麼選模型看用途：** 怕誤報選 RandomForest；怕漏掉選 NaiveBayes。
- **類別平衡**讓 J48 和 RandomForest 抓到更多熱門遊戲，但誤報也變多，第 1 個月尤其明顯；對 NaiveBayes 幾乎沒幫助。
- **限制：** 測試集只有 42 款熱門，差 1 款 Recall 就差 2.4 個百分點，小差距不要過度解讀。只適用於發售初期就上過榜的遊戲。
