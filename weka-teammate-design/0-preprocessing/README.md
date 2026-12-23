# 0. 資料前處理：現在用的欄位

[← 回總覽](../README.md)

這頁說明**目前版本**的資料怎麼整理。舊版欄位（`genres_Adventure`、`m0`–`m12`）請不要再用在報告裡。

## 資料怎麼從 21,000 筆變成 1,381 款

| 步驟 | 剩下 | 說明 |
|---|---:|---|
| Twitch 原始榜單 | 21,000 筆 | 105 個月 × 每月前 200 名 |
| 移除缺少名稱 | 20,999 筆 | 1 筆 |
| 排除 5 個非遊戲分類 | 20,573 筆 | 426 筆 |
| 對上 IGDB，只留 2016–2023 年發售的遊戲 | 9,202 筆 | 一筆是一款遊戲的一個月 |
| 整理成一款一列 | **1,381 款** | 後面分析都用這份 |

### 排除非遊戲分類

使用 `RemoveWithValues`，不是 `RemoveDuplicates`。

<img src="images/filter_settings.png" alt="RemoveWithValues 設定" width="480">

*看第 2 欄（遊戲名稱），刪掉編號 9、33、1099、1113、1176*

| 編號 | 分類 | 刪除筆數 |
|---:|---|---:|
| 9 | Talk Shows & Podcasts | 105 |
| 33 | Music | 105 |
| 1099 | Just Chatting | 73 |
| 1113 | Art | 73 |
| 1176 | Slots | 70 |

![排除後剩 20,573 筆](images/filter_result.png)
*刪除後編號會往前補，所以這張圖的第 9 號變成 FIFA 16。更多說明見 [Twitch 資料清理圖解](../../docs/01-twitch.md)*

## 特徵轉換：有＝1，沒有＝0

IGDB 把多個類型寫在同一格，例如 Stray 是「平台、冒險、獨立」。拆成很多欄後，Weka 才能分析。

![特徵欄位](images/fields_features.png)
*僅列 12 欄。共 56 欄：類型 22、題材 21、模式 6、視角 7*

<img src="images/example_features.png" alt="Elden Ring 和 Stray 的特徵" width="620">

跑 Apriori 前會再把 1 轉成 `yes`，因為它需要類別型資料。

## 月份對齊：發售當月＝第 0 個月

每款遊戲發售時間不同，對齊後才能比較「發售後同一個階段」。

![月份欄位](images/fields_months.png)
*僅列 12 欄。上榜 `listed` 和熱度 `strength` 各 10 欄（第 0–9 個月）*

<img src="images/example_months.png" alt="Elden Ring 和 Stray 的上榜月份" width="620">

*Elden Ring 到第 9 個月都還在榜，Stray 從第 2 個月就掉出榜*

## 檔案

完整 76 個欄位見 [fields.csv](fields.csv)（特徵 56 欄＋分群用 20 欄）。欄位表圖片是用這份清單排版的，不是 Weka 畫面；篩選的兩張是 Weka 截圖。
