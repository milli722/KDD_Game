# RQ2：發售後熱度走向

**研究問題：發售初期的熱度是否與後續熱度及衰退程度有關？**

目的：了解遊戲發售當月的直播觀看熱度能否反映後續熱度、相對於發售月的觀看數衰退程度，以及初期熱門的遊戲是否較容易在後續月份上榜。這與 RQ3 分析遊戲特徵、RQ4 分群熱度發展模式不同。

**狀態：主要分析完成，2026-12-23。** 最後一張 Weka 衰退相關截圖的轉換有誤；正確結果已以原始資料獨立重算，並提供可重建的輸入檔產生程式。原始截圖保留，不當作正確結果。

## 1. 資料與前處理

母表為 Game_Master_v2.arff（1,115 款遊戲、289 欄；[重建方式](../../implementation/python/README.md)）。M0 為發售日曆月，M1/M3/M6 為其後第 1/3/6 個日曆月，不是固定發售後 30/90/180 天。觀看數只在有有效榜單資料時取得；未上榜不等於零觀看數，不能填 0。

| 分析樣本 | 數量 | 用途 |
|---|---:|---|
| M0 有觀看數 | 855 | 初期熱度分組及後續上榜 |
| M0、M1 有觀看數 | 439 | 雙月可用配對數 |
| M0、M3 有觀看數 | 159 | 雙月可用配對數 |
| M0、M6 有觀看數 | 109 | 雙月可用配對數 |
| M0、M1、M3、M6 皆有觀看數 | 91 | 固定同一批遊戲的相關、衰退與迴歸比較 |

91 筆樣本能避免不同月份樣本數不一致，但非全部遊戲，偏向在指定月份均可取得觀看資料的遊戲；不表示中間每月連續上榜。

### Weka 操作：觀看數配對

1. Preprocess → Remove，attributeIndices = `124,125,127,130`，invertSelection=True（保留 Avg_viewers_m0、m1、m3、m6）。
2. RemoveWithValues 依序選 attributeIndex=1、2、3、4，matchMissingValues=True、splitPoint=0、invertSelection=False；剩餘 855、439、157、91 筆。各欄均為數值，且觀察到的觀看數皆大於 0。
3. 保存本機 RQ2_Paired_91.arff。原始值用於相關與迴歸，另存衰退版，勿覆蓋原始資料。

## 2. 後續熱度相關分析（Weka）

Select attributes → CorrelationAttributeEval + Ranker → Use full training set，依序設定 Class 為 M1、M3、M6。91 筆資料與四項觀看數變數。

| Pearson r | M0 | M1 | M3 | M6 |
|---|---:|---:|---:|---:|
| M0 | 1 | 0.711 | 0.651 | 0.677 |
| M1 | 0.711 | 1 | 0.779 | 0.817 |
| M3 | 0.651 | 0.779 | 1 | 0.936 |
| M6 | 0.677 | 0.817 | 0.936 | 1 |

M0 與 M1/M3/M6 均呈正相關；M3 與 M6 相關係數最高（0.936）。這是觀察資料的相關性，不是預測效能或因果關係。相關表可見 [correlations.csv](correlations.csv)（由主表重算完整精度，與 Weka 顯示一致）。

| Class = M1 | Class = M3 | Class = M6 |
|---|---|---|
| ![M1](screenshots/01_correlation_m1.webp) | ![M3](screenshots/02_correlation_m3.webp) | ![M6](screenshots/03_correlation_m6.webp) |

## 3. 熱度衰退程度

以每款遊戲 M0 為基準：衰退率 D_t = 100 × (M0 − Mt) / M0。正值為衰退、負值為成長；不把未上榜視為零。以同一批 91 款計算。

Weka Preprocess → unsupervised.attribute.MathExpression，expression=`100*(A1-A)/A1`、ignoreRange=`2-4`、invertSelection=True、ignoreClass=True（解除 class 的特殊處理，使 M6 也轉換）。成功的命令列顯示 `MathExpression -E 100*(A1-A)/A1 -V -R 2-4 -unset-class-temporarily`。只轉換欄位 2–4，M0 保持原始觀看數。

| 指標（%） | M1 | M3 | M6 |
|---|---:|---:|---:|
| 平均衰退率 | -9.714 | 46.622 | 43.904 |
| 中位衰退率 | 26.531 | 61.739 | 60.636 |
| 最小衰退率 | -631.726 | -113.232 | -242.406 |
| 最大衰退率 | 89.457 | 97.300 | 97.235 |
| 標準差（百分點） | 110.850 | 47.314 | 64.670 |
| 相對熱度中位數（M0=100） | 73.469 | 38.261 | 39.364 |

平均值、最小、最大、標準差來自使用者 Weka 截圖且經獨立核對；中位數由主表計算，見 [decay_summary.csv](decay_summary.csv)。M1 平均衰退率為負，反映極端成長值影響；中位數仍呈衰退。M3、M6 的相對熱度中位數均低於發售月，不能因 M6 略高便推論每款遊戲均回升。

| M1 衰退率 | M3 衰退率 | M6 衰退率 |
|---|---|---|
| ![M1](screenshots/04_decay_m1.webp) | ![M3](screenshots/05_decay_m3.webp) | ![M6](screenshots/06_decay_m6.webp) |

### 問題補充：M0 與衰退率是否相關？

直接用保留原始 M0 的衰退資料計算 Pearson r（Python 依主表獨立重算；非新 Weka 執行）。

| 目標 | n | r |
|---|---:|---:|
| M1 衰退率 | 91 | 0.143288 |
| M3 衰退率 | 91 | 0.169264 |
| M6 衰退率 | 91 | 0.218417 |

關聯程度較弱，不能說初期越熱門便必然維持熱度或衰退更快。衰退率與 M0 共享分母，有數學耦合；另受完整觀察樣本選擇限制。

**除錯紀錄（不採用）：** [最後一張原始 Weka 截圖](screenshots/13_decay_correlation_incorrect_transform.webp) 顯示 M0=0、M1=−0.114、M3=−0.209；重算發現完全符合 M0 被轉為常數 0、M1/M3 為衰退率、M6 仍為原始觀看數的情況，故不能用它回答衰退相關問題。這是依據輸出與主表數值核對的診斷，截圖未顯示完整最後一次 filter 設定，無法斷定當時的具體按鍵。若需要正確 Weka 截圖，使用上方正確 MathExpression 參數，確認 M0 非常數、M6 數值範圍 −242.406 至 97.235；或用下方重建程式產生 RQ2_Decay_91.arff，Class 選 Decay_m6_pct、CorrelationAttributeEval + Ranker，M0 應約 0.218（待 Weka 截圖驗證）。[正確獨立計算表](decay_correlations.csv)。

## 4. 迴歸模型：M0 預測 M6

由原始 RQ2_Paired_91 移除 M1/M3，僅保留 Avg_viewers_m0、Avg_viewers_m6。Class = Avg_viewers_m6（numeric），Classify → Cross-validation 10 folds。同一資料集與同一驗證設定，比較基準與兩種迴歸模型，避免把未來月份當作輸入。

| 模型 | CC | MAE | RMSE | RAE | RRSE |
|---|---:|---:|---:|---:|---:|
| ZeroR | -0.4025 | 6060.9985 | 10035.429 | 100% | 100% |
| LinearRegression | 0.5449 | **4686.4635** | 8765.5401 | **77.3216%** | 87.3459% |
| RandomForest | **0.6418** | 4919.666 | **8359.4455** | 81.1692% | **83.2993%** |

- ZeroR：訓練集平均值 5545.7692；交叉驗證各折平均值不同，CC 負值不代表遊戲真實的負相關。
- LinearRegression：`-S 0 -R 1.0E-8 -num-decimal-places 4`；全訓練模型 M6 = 0.2622 × M0 + 1284.3645。
- RandomForest：`-P 100 -I 100 -num-slots 1 -K 0 -M 1.0 -V 0.001 -S 1`，100 棵樹。
- LinearRegression 的 MAE 最小；RandomForest 的 CC 最高、RMSE 最小。兩者均優於 ZeroR 的 MAE、RMSE，但誤差仍大；不能說有高準確度。相關係數不是分類正確率。
- 以已提供的 10-fold 結果作比較，不為提高分數繼續調參。未有獨立測試組，結論限該 91 筆樣本。

| RandomForest | ZeroR | LinearRegression |
|---|---|---|
| ![RF](screenshots/07_random_forest_10fold.webp) | ![ZeroR](screenshots/08_zeror_10fold.webp) | ![LR](screenshots/09_linear_regression_10fold.webp) |

[Weka 模型結果 CSV](regression_results.csv)

## 5. 高、中、低初期熱度與後續上榜

為補充完整配對樣本的偏差，另用全部 855 款有 M0 觀看數的遊戲。三個後續月份的上榜狀態均可觀察；0 表示當月未上榜，1 表示當月上榜，不代表觀看數為 0。

### Weka 操作

1. 從母表重新開始，Remove：`124,7,9,12`、invertSelection=True；保留 Avg_viewers_m0、m1、m3、m6。
2. RemoveWithValues：attributeIndex=1、matchMissingValues=True、splitPoint=0、invertSelection=False，得 855 筆。
3. NumericToNominal：attributeIndices=`2-4`，轉換上榜狀態為 nominal。
4. unsupervised.attribute.Discretize：`-F -B 3 -M -1.0 -R 1 -precision 6`（等頻三組，與 RQ3 門檻一致）。
5. 選第一欄 Avg_viewers_m0，下方 Class 依序選 m1、m3、m6，查看堆疊圖。

| 初期熱度 | 人數門檻 | n | M1 上榜 | M3 上榜 | M6 上榜 |
|---|---|---:|---:|---:|---:|
| Low | ≤977 | 285 | 81 (28.42%) | 20 (7.02%) | 16 (5.61%) |
| Mid | >977 且 ≤2738 | 285 | 130 (45.61%) | 31 (10.88%) | 20 (7.02%) |
| High | >2738 | 285 | 228 (80.00%) | 108 (37.89%) | 73 (25.61%) |
| 全體 | — | 855 | 439 (51.35%) | 159 (18.60%) | 109 (12.75%) |

筆數和上榜比例由主表核對；Weka 堆疊圖顯示三組各 285 筆。高熱度組 M6 上榜率為低熱度組的 73/16 ≈ 4.56 倍。三組上榜比例均下降，但指定月份上榜可能是再次上榜，不等同於連續上榜或存活率。

| M1 | M3 | M6 |
|---|---|---|
| ![M1](screenshots/10_listing_m1.webp) | ![M3](screenshots/11_listing_m3.webp) | ![M6](screenshots/12_listing_m6.webp) |

[完整上榜交叉統計 CSV](listing_crosstab.csv)

## 6. 結論及限制

發售當月與後續觀察到的觀看熱度具有正相關，但對長期觀看數的精確預測仍有相當誤差。發售當月熱門組在後續月份較容易上榜；然而，初期熱度與相對衰退幅度的直接關聯較弱，不能將「較易上榜」等同「衰退率較小」。這些結果限於研究樣本；不能解釋未上榜遊戲的真實觀看數、判定因果或推論個別遊戲的連續上榜時間。

## 7. 重建與檔案

```bash
python analysis/rq2/prepare_rq2.py /path/to/Game_Master_v2.csv /path/to/local_output
```

需要 pandas、numpy。以上程式從既有母表重建 91 筆原始配對、M0/M6 迴歸輸入、正確衰退率輸入、855 筆上榜資料，並重算相關矩陣、衰退統計、配對數和交叉統計。Weka 迴歸評估為人工實際執行的截圖與 CSV，不由 Python 模擬。依原 repo 慣例不提交母表或逐遊戲輸入檔。

- [prepare_rq2.py](prepare_rq2.py)
- [各配對樣本數](sample_counts.csv)
- [13 張原始 Weka 截圖](screenshots/)（第 13 張為錯誤轉換留存）

歷史 [RQ1-2 上榜時間](../rq1/rq1-2/README.md) 與 [paired metrics](../rq1/archive/RQ1_2_Heat_Paired_Metrics.csv) 保留作補充，不取代本題的正式分析。
