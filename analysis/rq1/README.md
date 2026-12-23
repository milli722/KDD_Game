> **舊版編號（2026-12-23 以前的研究設計）**：目前 RQ1 已改為發售前與發售當月熱度，請看 [最新 RQ1](CURRENT.md) 及 [四題完成與待辦](../PROGRESS.md)。以下保留歷史分析原文。

# RQ1｜遊戲特徵與 Twitch 熱度

本目錄沿用共用 Game_Master 主表。每列為一款遊戲，資料檔由本機產生，GitHub 保存程式、設定及彙總結果。

| 子題 | 研究問題 | 衡量 |
|---|---|---|
| [RQ1-1](rq1-1/README.md) | 哪些遊戲特徵與較高的初期直播熱度有關？ | Avg_viewers_m1，依本次分析分為三組 |
| [RQ1-2](rq1-2/README.md) | 哪些遊戲特徵與較長的直播上榜時間有關？ | listed_months_10，m0～m9 上榜月數 |
| [暫存分析](archive/README.md) | 保留未採為主要結論的嘗試 | 早期高熱度分類與走勢比較 |

## 重建輸入

在本目錄執行，需 Python 與 pandas。主表為小組共用版本，路徑依電腦調整。

```bash
python -m pip install pandas
python prepare.py /path/to/Game_Master.csv ./local_input
```

預期產生 555 筆初期熱度資料、1,115 筆上榜月數資料、1,044 筆分群資料。程式另存本機 IGDB ID 對照表，供核對資料順序。輸入檔含 56 個遊戲特徵。缺值保留為 ?。

主表中的 m0 為 IGDB 首發當月，m1 為下一個月。m0～m9 是是否進入 Twitch 當月前 200 名。未上榜無法得知實際觀看人數。樣本以曾上榜且完成配對的遊戲為主，不能推論所有遊戲的爆紅機率。研究結果為關聯，無法證明因果。

## 補充排名

[不使用 InfoGain 的 Pearson 與 Spearman 排名](supplementary/README.md)

[Weka Correlation 與 ReliefF 實測結果](weka/README.md)
