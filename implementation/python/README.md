# 重建共用主表

[前處理簡報與圖解](../../docs/02-preprocessing.md) · [欄號、類型與缺值筆數](Fields.csv) · [Python 程式](build.py)

這支程式從已完成的日期與名稱審查接續。使用原始 CSV 重建，不讀隊友的分析結果。這裡只公開程式與欄位字典，資料檔沿用小組手上的版本。

1. 使用 Game_Master 壓縮檔內的 checks 資料夾，確認 Game_Date_Check.csv、Games_Need_Review.csv 在 build.py 旁的 checks 內。這兩份是前一步產物，程式不會單靠原始檔產生審查決策。
2. 原始資料夾需有 twitch_top_games_monthly.csv、twitch_categories.csv、twitch_global_monthly.csv、igdb_games_2016_2023.csv、steam_games.csv、steamcharts_first_12_months.csv、steam_reviews_monthly.csv。全站月資料只備查。
3. 在程式所在目錄執行下列指令，將路徑換成自己的位置。重跑會更新同名輸出，請將個別實驗另存。

```cmd
python -m pip install pandas
python build.py "D:\data\raw"
```

## 驗收

| 檢查 | 預期 |
|---|---:|
| Game_Master.arff 及 CSV | 1,115 列、287 欄 |
| 第 19 欄 listed_months_10 大於 0 | 1,044 列 |
| 第 86 欄 steam_status 為 aligned | 599 列 |
| 第 87、88 欄都有值 | 311 列 |

第 6～15 欄為 m0～m9，第 22～77 欄為 IGDB 標籤。欄號限原始主表。CSV 空值與 ARFF 問號都代表未知。Game_Key.csv 的 review_igdb_id 對主表 igdb_id，排序後仍用 ID 連接。audit 保留配對及衝突，reference 留存各來源明細。不同實驗各自從主表選欄與篩選。
## v2：新增發售前一月資料（2026-12-23）

新版在舊 287 欄之後附加第 288 欄 `m_minus_1`（上榜狀態）和第 289 欄 `Avg_viewers_m_minus_1`（實際平均觀看數）。原有欄號、1,115 列與欄位值不變。使用原版 Game_Master 資料夾，另存新資料夾，不覆寫原始檔。

```cmd
python extend_master.py "D:\\Game_Master" "D:\\Game_Master_v2"
```

輸出 Game_Master_v2.arff、Game_Master_v2.csv、Fields_v2.csv、Game_Key.csv。原版主檔資料與 audit 不在 repo 內，沿用小組本機資料包。

驗收：1,115 × 289；m_minus_1 為 1/0/? 的筆數分別為 63/1040/12；前月平均觀看數有 63 筆；前後兩月均有數值 62 筆。詳見 [RQ1](../../analysis/rq1/CURRENT.md)。

[擴充程式](extend_master.py) · [新版欄位字典](Fields_v2.csv) · [主檔 v2 說明](README_v2.txt)

