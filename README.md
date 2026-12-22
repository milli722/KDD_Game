# Twitch 遊戲熱度分析與持續性預測

哪些遊戲只在發售初期受到關注，哪些能持續留在 Twitch 每月前 200 名？我們用 Weka 分析每月榜單，後續將結合 IGDB 遊戲屬性與 Steam 玩家資料。

**目前進度**　完成 Twitch 第一輪清理，從 21,000 筆榜單紀錄留下 20,573 筆，共 12 欄。同一款遊戲可以上榜多個月，因此還不能把筆數當成遊戲數。

| 想了解什麼 | 從這裡開始 |
|---|---|
| 為什麼刪除 427 筆？如何讀 Weka 畫面？ | [01 · Twitch 資料清理圖解](docs/01-twitch.md) |
| 要在自己電腦重做一次 | [Weka 參數與驗收方式](implementation/weka/README.md) |
| 要核對刪除了哪些分類 | [分類名稱、編號與筆數](implementation/weka/exclusions.csv) |

## 後續研究

1. 觀察遊戲發售前後的上榜比例，並比較不同類型的觀看熱度。
2. 比較直播熱度、Steam 玩家趨勢和初期表現與後續人氣的關係。
3. 以分群和關聯規則探索熱度走勢與遊戲特徵。
4. 在同一批初期上榜的遊戲中，比較只用遊戲屬性和加入初期直播數據的預測效果。

下一步先檢查重複紀錄及其餘欄位缺失，再配對 IGDB 並篩選 2016–2023 年發售的遊戲。原始榜單涵蓋 2016 年 1 月至 2024 年 9 月。

[原始榜單來源](https://www.kaggle.com/datasets/rankirsh/evolution-of-top-games-on-twitch/data) · [隊友的研究設計](https://github.com/willy1236/dm-final-game-popularity/blob/main/docs/analysis.md)
