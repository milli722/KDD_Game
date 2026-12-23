# Weka 重跑：採用隊友的分析設計

這個資料夾是**目前採用的版本**：資料和分析設計都照[隊友的 analysis.md](https://github.com/willy1236/dm-final-game-popularity/blob/main/docs/analysis.md)，工具改用 Weka 3.8.7 重跑。原本的 [`analysis/`](../analysis/PROGRESS.md)（舊版 RQ1–RQ4）用的是不同的資料切法，**兩邊的數字不能混用**。

## 30 秒看懂

> 多數遊戲在 Twitch 上只紅一兩個月。能不能紅得久，看**發售頭一兩個月的直播表現**最準；遊戲特徵中，**期待度高、多人模式**的遊戲比較容易撐得久。

## 分析流程

```mermaid
flowchart LR
    D["1,381 款遊戲<br/>Twitch＋IGDB＋Steam"] --> C["1 分群<br/>熱度走勢有哪幾種"]
    C --> R["2 關聯規則<br/>什麼特徵常在哪一群"]
    D --> P["3 分類<br/>預測會不會持續熱門"]
    D --> F["4 特徵重要性<br/>哪些欄位最有用"]
    P --> K["5 組員版核對"]
```

| 步驟 | 要回答的問題 | 方法 | 一句話結果 |
|---|---|---|---|
| [0 資料前處理](0-preprocessing/README.md) | 資料怎麼整理？ | RemoveWithValues、特徵轉換、月份對齊 | 21,000 筆榜單整理成 1,381 款遊戲 |
| [1 分群](1-clustering/README.md) | 熱度走勢有哪幾種？ | SimpleKMeans，EM 對照 | 53% 的遊戲前 10 個月最多上榜 1 個月，只有 3% 一直熱門 |
| [2 關聯規則](2-association-rules/README.md) | 什麼特徵的遊戲撐得久？ | Apriori | 期待度高、多人模式較常撐得久；獨立、解謎較常只紅 1 個月 |
| [3 分類](3-classification/README.md) | 能不能提早預測？ | J48、RandomForest、NaiveBayes | 可以，第 1 個月 ROC 0.936，第 3 個月 0.984（RandomForest） |
| [4 特徵重要性](4-feature-ranking/README.md) | 哪些資料最有用？ | InfoGain、CfsSubset | 前 7 名都是直播數據，遊戲類型在後 |
| [5 組員版核對](5-teammate-weka-check/README.md) | 組員的 Weka 結果對嗎？ | 同設定重跑 | 完全重現；建議測試集改用 388 款 |
| [6 報告用視覺化圖](6-visualize/README.md) | 報告要放哪些圖、怎麼講？ | Weka 視覺化 | 決策樹、分群散布圖、特徵分布、預測對錯圖，附講法 |

## 對照隊友：哪一步對到哪裡

| 我的步驟 | 隊友 Python 版（analysis.md 段落） | 組員 Weka 版 | 是否一致 |
|---|---|---|---|
| 1 分群 | [熱度曲線分群](https://github.com/willy1236/dm-final-game-popularity/blob/main/docs/analysis.md#熱度曲線分群) | [weka_analysis.zip](https://github.com/willy1236/dm-final-game-popularity/blob/main/weka_analysis.zip) | Python 96.6% 同群；Weka 完全相同 |
| 2 關聯規則 | [關聯規則](https://github.com/willy1236/dm-final-game-popularity/blob/main/docs/analysis.md#關聯規則) | 同上 | Python 方向一致；Weka 完全相同，另補「當缺值」 |
| 3 分類 | [分類模型](https://github.com/willy1236/dm-final-game-popularity/blob/main/docs/analysis.md#分類模型) | 無，這次新增 | NaiveBayes 混淆矩陣完全相同，其他方向一致 |
| 4 特徵重要性 | [重要特徵](https://github.com/willy1236/dm-final-game-popularity/blob/main/docs/analysis.md#重要特徵) | [results/prediction](https://github.com/willy1236/dm-final-game-popularity/tree/main/results/prediction) | 結論一致；Weka 分數相同 |
| 5 組員版核對 | 無 | [results/prediction](https://github.com/willy1236/dm-final-game-popularity/tree/main/results/prediction) | 完全相同 |

資料也核對過：用手上的資料重跑隊友的分群、規則和分類程式，輸出和他 repo 的檔案完全相同。

## 大總結：對應六個研究目的

| 研究目的 | 這次 Weka 的答案 | 依據 | 還要搭配隊友的什麼 |
|---|---|---|---|
| **1 發售前後的熱度變化** | 發售後多數很快退燒：730／1,381 款前 10 個月最多上榜 1 個月 | [分群](1-clustering/README.md) | 逐月曲線，以及發售「前」的變化（Weka 沒做） |
| **2 直播數據與後續人氣的關係** | 有關。最能分辨後續是否熱門的前 7 個欄位都是直播數據 | [特徵重要性](4-feature-ranking/README.md) | 實況主數量、最高觀看人數的個別比較，以及 Steam 驗證 |
| **3 不同類型的熱門程度** | 只有間接答案：獨立、解謎較常只紅 1 個月 | [關聯規則](2-association-rules/README.md) | 各類型的觀眾與頻道占比，**主要答案在隊友的描述分析** |
| **4 初期表現對後續人氣的影響** | 關聯很強。訓練集中第 3 個月不在榜的 480 款，只有 2 款後來持續熱門 | [分類的決策樹](3-classification/README.md) | 初期與後期觀看人數的逐月相關 |
| **5 容易受關注的特徵** | 期待度高、多人模式、多人＋合作的遊戲較常長期在榜 | [關聯規則](2-association-rules/README.md) | Steam 好評率與玩家喜好 |
| **6 建立預測模型** | 做得到。第 1 個月 RandomForest 的 Precision 0.793、Recall 0.548；第 3 個月升到 0.780、0.762 | [分類](3-classification/README.md) | 信賴區間與門檻敏感度 |

**串起來的故事：** 多數遊戲很快退燒（目的 1）→ 期待度高、多人遊戲比較撐得住（目的 3、5）→ 但真正關鍵是頭一兩個月的直播表現（目的 2、4）→ 所以發售第 1 個月就能預測，第 3 個月更準（目的 6）。

## 使用結果時要注意

- **都是相關，不是因果。** 不能說「加入多人模式就會紅」。
- **樣本都是曾進過前 200 名的遊戲**，不能回答「從沒上榜的遊戲會不會紅」。
- 沒上榜代表觀看人數未知，不是 0 人。
- 引用數字時註明是 Weka 版或 Python 版，不要放在同一欄比較。

## 和舊版 `analysis/` 差在哪

| | 舊版 | 這一版 |
|---|---|---|
| 遊戲數 | 1,115 款 | 1,381 款 |
| 分群樣本 | 68 款（10 個月都有觀看數） | 651 款（至少上榜 2 個月），另有 730 款直接歸組 |
| 分群看什麼 | 相對發售月漲跌多少 | 有沒有上榜＋熱度高低 |
| 預測什麼 | 發售當月熱度高／中／低 | 之後會不會持續上榜 |
| 測試方式 | 交叉驗證 | 用舊遊戲訓練、新遊戲測試 |

## 名詞

- **第 0 月（m0）**：發售當月；m1 是下個月。
- **上榜**：進入 Twitch 當月前 200 名。
- **占比**：該遊戲占整個 Twitch 平台的比例，方便不同年份比較。
- **期待度（hypes）**：IGDB 上發售前的追蹤人數。

## 重現方式

程式在 [reproduce/scripts](reproduce/scripts/)，Weka 完整文字輸出在 [reproduce/weka-output](reproduce/weka-output/)，每款遊戲的群別在 [heat_groups.csv](reproduce/heat_groups.csv)，步驟見 [reproduce/README.md](reproduce/README.md)。

截圖由程式自動操作 Weka Explorer 拍攝；ROC 曲線和決策樹視窗是以相同設定重新訓練後開啟的。
