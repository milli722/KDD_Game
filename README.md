# Twitch 遊戲熱度分析與持續性預測

以 Twitch 每月前 200 名榜單、IGDB 遊戲屬性及 Steam 資料，研究遊戲發售前後、熱門特徵與後續熱度發展。主要資料探勘工具為 **Weka**。

> ## ⭐ 目前採用版本：[Weka 重跑（隊友分析設計）](weka-teammate-design/README.md)
>
> 分群、關聯規則、分類預測與特徵重要性，附截圖、白話說明、隊友對照，以及對應六個研究目的的總結。
>
> 本頁以下是**舊版 RQ1–RQ4**，資料切法不同，保留作紀錄，數字不要和新版混用。

**共用主表 v2 已完成：1,115 款遊戲、289 欄。** 前 287 欄完整保留，只新增發售前一月上榜狀態與平均觀看數。 每列一款遊戲；不同實驗依問題選欄與篩選樣本，不更改主表。

## 舊版研究問題與進度（2026-12-23）

| 研究問題 | 想知道什麼 | 資料探勘方法 | 進度 |
|---|---|---|---|
| [RQ1：發售前後熱度變化](analysis/rq1/CURRENT.md) | 發售前的熱度與發售當月的熱度是否有關？ | 相關分析、迴歸分析、上榜交叉統計 | 已完成（62 筆數值配對、1,103 筆上榜分析） |
| [RQ2：發售後熱度走向](analysis/rq2/README.md) | 發售初期的熱度是否與後續熱度及衰退程度有關？ | 相關分析、迴歸分析、熱度衰退率與上榜交叉統計 | 已完成（91 筆完整配對、855 筆上榜分析；衰退相關性已另行核對） |
| [RQ3：熱門遊戲特徵](analysis/rq3/README.md) | 哪些遊戲類型、主題、模式及特徵組合容易出現在熱門遊戲中？ | 關聯規則分析；分類、迴歸及特徵排序作輔助 | 主要實驗已跑 |
| [RQ4：熱度走向分群](analysis/rq4/README.md) | 遊戲發售後有哪些不同的熱度發展模式？ | 分群分析 | 已完成（68 款完整觀看軌跡，K-means K=2–5、EM 四群） |

➡ [完成與待辦清單](analysis/PROGRESS.md) · [RQ1 原始截圖、結果與參數](analysis/rq1/CURRENT.md) · [RQ2 原始截圖、結果與參數](analysis/rq2/README.md) · [RQ3 原始截圖、結果與參數](analysis/rq3/README.md) · [RQ4 原始截圖、群中心及特徵分析](analysis/rq4/README.md)

### 前處理及資料重建

- [01 · Twitch 資料清理圖解](docs/01-twitch.md)
- [02 · 前處理四頁簡報稿與圖檔](docs/02-preprocessing.md)：逐頁講稿、Weka 實作截圖、《Stray》配對範例。
- [Python 處理程式與欄位索引](implementation/python/README.md)
- [Weka 參數與驗收方式](implementation/weka/README.md)
- [刪除分類名稱、編號與筆數](implementation/weka/exclusions.csv)

研究範圍：2016–2023 年首發、曾上榜且通過配對檢查的遊戲。原始榜單涵蓋 2016-01 至 2024-09。m0 為首發日曆月，m1 為次月；未上榜不代表零人觀看。

[原始榜單來源](https://www.kaggle.com/datasets/rankirsh/evolution-of-top-games-on-twitch/data) · [隊友的研究設計](https://github.com/willy1236/dm-final-game-popularity/blob/main/docs/analysis.md)

### 歷史實驗（舊編號）

保留所有舊版檔案；新 RQ 編號以本頁為準。舊 RQ1-1 是遊戲特徵與 m0/m1 熱度（現 RQ3 輔助），舊 RQ1-2 是上榜時間與上榜型態（現 RQ2/RQ4 輔助），不等於目前新 RQ1/RQ2 已完成。

- [舊 RQ1-1 初期直播熱度](analysis/rq1/rq1-1/README.md)
- [舊 RQ1-2 直播上榜時間](analysis/rq1/rq1-2/README.md)
- [舊輸入重建與暫存分析](analysis/rq1/README.md)
