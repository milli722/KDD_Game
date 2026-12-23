# 4. 特徵重要性（InfoGain、CfsSubset）

[← 回總覽](../README.md)

## 在做什麼

找出「**哪些欄位最能分辨遊戲之後會不會持續上榜**」。只用訓練集 620 款計算，沒有看測試集。

- **InfoGain（資訊增益）**：每個欄位單獨打分數，越高越有用，0 代表看不出幫助。
- **CfsSubset**：挑一組「各自有用、彼此又不重複」的欄位。

## 結果：第 1 個月結束時

![第 1 個月 InfoGain](images/month1_infogain.png)
*左邊是分數，右邊是欄位名稱，由高到低排列*

| 名次 | 欄位 | 意思 | 分數 |
|---:|---|---|---:|
| 1 | `peak_ratio_m0` | 第 0 月最高／平均觀看人數 | 0.181 |
| 2 | `channels_share_m0` | 第 0 月頻道數占比 | 0.144 |
| 3 | `log_viewers_share_m0` | 第 0 月觀眾占比 | 0.139 |
| 4 | `log_viewers_share_m1` | 第 1 月觀眾占比 | 0.126 |
| 5 | `channels_share_m1` | 第 1 月頻道數占比 | 0.114 |
| 6 | `peak_ratio_m1` | 第 1 月最高／平均觀看人數 | 0.099 |
| 7 | `listed_m1` | 第 1 月有沒有上榜 | 0.089 |
| 8 | `genre_indie` | 是不是獨立遊戲 | 0.054 |
| 9 | `mode_multiplayer` | 有沒有多人模式 | 0.047 |

前 7 名全是直播數據，第 8 名才開始是遊戲特徵。

`peak_ratio` 高，代表觀眾集中在短時間的高峰，例如首發活動。隊友的統計是：之後持續上榜的遊戲中位數 9，沒有的是 34，所以**這個數字越低越好**。

## 結果：第 3 個月結束時

![第 3 個月 InfoGain](images/month3_infogain.png)
*第 1 名變成第 3 月有沒有上榜（0.326），第 2 名是第 2 月有沒有上榜（0.221）*

## 組員的 75 特徵版本

[InfoGain](images/team_infogain.png)前九名也都是頭兩個月的直播數據；[CfsSubset](images/team_cfs.png) 從 75 個欄位挑出 11 個。

## 對照隊友

| 隊友的部分 | 比較 |
|---|---|
| [analysis.md「重要特徵」](https://github.com/willy1236/dm-final-game-popularity/blob/main/docs/analysis.md#重要特徵)（Python，RandomForest 重要度） | 算法不同，名次不會一樣，但結論相同：直播數據在前，遊戲屬性在後 |
| [results/prediction 實驗三](https://github.com/willy1236/dm-final-game-popularity/tree/main/results/prediction)（組員 Weka） | InfoGain 分數和 CfsSubset 選出的 11 個欄位都相同 |

## 小結

- **發售頭兩個月的直播表現，比遊戲類型更能看出後續會不會紅。**
- 遊戲特徵中最有用的是「是不是獨立遊戲」和「有沒有多人模式」，和[關聯規則](../2-association-rules/README.md)的方向一致。
- **限制：** InfoGain 一次只看一個欄位，看不到組合效果，也不會告訴你方向是好是壞。
