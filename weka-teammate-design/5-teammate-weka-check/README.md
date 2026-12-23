# 5. 組員 Weka 分類版的重跑核對

[← 回總覽](../README.md)

## 在做什麼

組員在 [results/prediction](https://github.com/willy1236/dm-final-game-popularity/tree/main/results/prediction) 已用 Weka 做過一版分類。這裡用同樣的檔案和設定重跑，確認結果重現得出來，並檢查測試集款數的差異。

和[第 3 步](../3-classification/README.md)的差別：這版用 75 個特徵（多了 Steam 支援平台等欄位）、RandomForest 100 棵樹，並多比較 IBk、欠採樣和特徵篩選。

![輸入資料](images/team_0_preprocess.png)

## 為什麼有 430 和 388 兩種款數

| 測試集 | 說明 |
|---|---|
| 430 款 | 組員 Weka 版使用，2021–2023 年發售的全部遊戲 |
| 388 款 | `analysis.md` 使用，只留發售後 13 個月資料都完整的遊戲 |

差的 42 款都在 2023 年 10–12 月發售。Twitch 資料只到 2024-09，它們還沒滿 12 個月，**沒有資料的月份被當成沒上榜**，可能把熱門遊戲誤標成不熱門。**建議報告統一使用 388 款。**

## 結果

| 測試集 | 模型 | Accuracy | Precision | Recall | ROC | PRC | TP／FP／FN／TN | 截圖 |
|---|---|---:|---:|---:|---:|---:|---|---|
| 430 款 | J48 | 89.1% | 0.491 | 0.587 | 0.709 | 0.368 | 27／28／19／356 | [圖](images/team430_J48.png) |
| 430 款 | RandomForest | 94.0% | 0.813 | 0.565 | 0.911 | 0.721 | 26／6／20／378 | [圖](images/team430_RF.png) |
| 430 款 | NaiveBayes | 87.0% | 0.429 | 0.652 | 0.853 | 0.424 | 30／40／16／344 | [圖](images/team430_NB.png) |
| 430 款 | IBk | 77.7% | 0.216 | 0.413 | 0.617 | 0.152 | 19／69／27／315 | [圖](images/team430_IBk.png) |
| 430 款 | RandomForest＋ClassBalancer | 91.9% | 0.608 | 0.674 | 0.916 | 0.723 | 31／20／15／364 | [圖](images/team430_RF_ClassBalancer.png) |
| 430 款 | RandomForest＋SpreadSubsample | 84.9% | 0.404 | 0.870 | 0.906 | 0.697 | 40／59／6／325 | [圖](images/team430_RF_SpreadSubsample.png) |
| 430 款 | RandomForest＋CfsSubset | 93.5% | 0.781 | 0.543 | 0.902 | 0.671 | 25／7／21／377 | [圖](images/team430_RF_CfsSubset.png) |
| 388 款 | J48 | 88.9% | 0.491 | 0.619 | 0.710 | 0.377 | 26／27／16／319 | [圖](images/team388_J48.png) |
| 388 款 | RandomForest | 94.3% | 0.833 | 0.595 | 0.926 | 0.755 | 25／5／17／341 | [圖](images/team388_RF.png) |
| 388 款 | NaiveBayes | 86.9% | 0.431 | 0.667 | 0.865 | 0.443 | 28／37／14／309 | [圖](images/team388_NB.png) |
| 388 款 | IBk | 77.8% | 0.232 | 0.452 | 0.635 | 0.164 | 19／63／23／283 | [圖](images/team388_IBk.png) |
| 388 款 | RandomForest＋ClassBalancer | 92.0% | 0.612 | 0.714 | 0.932 | 0.760 | 30／19／12／327 | [圖](images/team388_RF_ClassBalancer.png) |
| 388 款 | RandomForest＋SpreadSubsample | 85.6% | 0.424 | 0.929 | 0.931 | 0.731 | 39／53／3／293 | [圖](images/team388_RF_SpreadSubsample.png) |
| 388 款 | RandomForest＋CfsSubset | 93.8% | 0.800 | 0.571 | 0.912 | 0.693 | 24／6／18／340 | [圖](images/team388_RF_CfsSubset.png) |

| 模型／處理 | 白話 |
|---|---|
| IBk | 找最像的一款遊戲來猜 |
| ＋ClassBalancer | 提高少數 `yes` 的權重 |
| ＋SpreadSubsample | 刪掉部分 `no`，讓兩類一樣多 |
| ＋CfsSubset | 只留 11 個精選特徵 |

![RF＋ClassBalancer，388 款](images/team388_RF_ClassBalancer.png)
*388 款、RandomForest＋ClassBalancer（組員選定的主力設定）*

![ROC](images/team388_RF_ClassBalancer_ROC.png)
*同一設定的 ROC 曲線，面積 0.932*

其他截圖都在 [images](images/)，檔名是 `team款數_模型.png`。[J48 決策樹](images/team430_J48_tree.png)太大、節點重疊，報告建議改用第 3 步的樹圖。

## 小結

- 430 款的 7 組結果和組員紀錄**完全相同**，可以放心引用。
- 改用 388 款後，各模型的 ROC 都略升，**模型排名的結論不變**：RandomForest 系列最好，IBk 最差。
- 欠採樣抓到最多熱門遊戲（39／42），但誤報 53 款；ClassBalancer 比較平衡（30／42，誤報 19 款）。
