[回首頁](../../README.md) · [查看操作截圖與原因](../../docs/01-twitch.md)

# Weka 3.8.7 操作紀錄

在 Explorer → Preprocess 開啟原始 twitch_top_games_monthly.csv。確認 21,000 筆、12 欄，第 2 欄 Game 為 Nominal。以下兩次都使用 Choose → filters → unsupervised → instance → RemoveWithValues。

| 參數 | ① 移除缺名列 | ② 排除五個分類 |
|---|---|---|
| attributeIndex | 2 | 2 |
| nominalIndices | first-last | 9,33,1099,1113,1176 |
| invertSelection | True | False |
| matchMissingValues | True | False |
| modifyHeader | False | True |
| 預期 Instances | 20,999 | 20,573 |

1. 先套用第一欄設定，按 OK → Apply。點 Game，檢查 Missing 為 0。
2. 對照 [exclusions.csv](exclusions.csv) 的五個名稱與 Count。若 No. 不同，依當次畫面調整編號。套用第二欄設定時，記得把 invertSelection 改回 False。
3. 確認 20,573 筆、12 欄。若筆數不符，用 Undo 回上一步核對。不要重複按 Apply，移除類別後編號可能改變。
4. 建議按 Save 另存 twitch_step01.arff，保留原始 CSV。此資料夾只收錄重做所需的設定與對照表。

後續檢查重複時，先區分整列相同和同一遊戲在不同月份上榜。跨月紀錄是追蹤熱度的依據，不能只依遊戲名稱去重。
