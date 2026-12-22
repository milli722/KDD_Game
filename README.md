# Twitch 遊戲熱度分析與持續性預測

哪些遊戲只在發售初期受到關注，哪些能持續留在 Twitch 每月前 200 名？我們用 Weka 分析每月榜單，並整合 IGDB 遊戲屬性與 Steam 玩家資料。

**前處理已完成**　共用主表有 1,115 款遊戲、287 欄。每列代表一款遊戲，實驗時再依研究問題選欄及篩選樣本。

**做簡報先看 [02 · 前處理四頁簡報稿與圖檔](docs/02-preprocessing.md)**　含逐頁講稿、Weka 實作截圖與《Stray》配對範例。

| 想了解什麼 | 從這裡開始 |
|---|---|
| 為什麼刪除 427 筆？如何讀 Weka 畫面？ | [01 · Twitch 資料清理圖解](docs/01-twitch.md) |
| 要了解 Python 如何建立主表 | [處理程式與欄位索引](implementation/python/README.md) |
| 要在自己電腦重做一次 | [Weka 參數與驗收方式](implementation/weka/README.md) |
| 要核對刪除了哪些分類 | [分類名稱、編號與筆數](implementation/weka/exclusions.csv) |

## 後續研究

1. 觀察遊戲發售前後的上榜比例，並比較不同類型的觀看熱度。
2. 比較直播熱度、Steam 玩家趨勢和初期表現與後續人氣的關係。
3. 以分群和關聯規則探索熱度走勢與遊戲特徵。
4. 在同一批初期上榜的遊戲中，比較只用遊戲屬性和加入初期直播數據的預測效果。

研究範圍為 2016–2023 年首發、曾上榜且通過配對檢查的遊戲。原始榜單涵蓋 2016 年 1 月至 2024 年 9 月。

[原始榜單來源](https://www.kaggle.com/datasets/rankirsh/evolution-of-top-games-on-twitch/data) · [隊友的研究設計](https://github.com/willy1236/dm-final-game-popularity/blob/main/docs/analysis.md)

## RQ1 分析

- [RQ1-1 初期直播熱度](analysis/rq1/rq1-1/README.md)
- [RQ1-2 直播上榜時間](analysis/rq1/rq1-2/README.md)
- [輸入重建與暫存分析](analysis/rq1/README.md)
