# 熱度分類（RQ3 輔助）

## Weka 操作

1. 開啟 RQ1_1_Release_Month_Numeric.arff（855×57）。
2. Preprocess → unsupervised.attribute.Discretize；attributeIndices=last，bins=3，useEqualFrequency=True（若 class 已設定，先 unset class），結果為三組各 285 筆。
3. Classify → Class=Avg_viewers_m0（Nom），Cross-validation。比較 ZeroR、J48、RandomForest、NaiveBayes 的 5/10/20 folds；再以 10-fold 試參數。
4. J48 結果按右鍵 Visualize tree；調大 minNumObj（M）簡化樹。RF computeAttributeImportance 是全模型重要性，非因果。

[完整模型比較 CSV](results.csv) · [原始截圖](screenshots/)

| 模型（原始設定） | 5-fold Accuracy | 10-fold Accuracy | 20-fold Accuracy |
|---|---:|---:|---:|
| ZeroR | — | 32.75% | — |
| J48 C=0.25，M=2 | 45.73% | 44.21% | 45.15% |
| RandomForest 100 trees | 46.67% | 46.55% | 45.96% |
| NaiveBayes | 44.56% | 45.38% | 44.44% |

### 參數比較（10-fold）

J48 C=0.1/M=2：45.96%；C=0.5/M=2：43.16%。RF 200 trees：47.49%；300 trees：47.84%（本批最高）。RF 300 的 weighted F1=0.477、Kappa=0.2175、weighted ROC AUC=0.641；高熱門 precision=0.506、recall=0.474、F1=0.489。

混淆矩陣（列為實際；欄為預測）

|  | 低 | 中 | 高 |
|---|---:|---:|---:|
| 低 | 156 | 68 | 61 |
| 中 | 96 | 118 | 71 |
| 高 | 74 | 76 | 135 |

J48 C=0.25 簡化樹：M=10（30 葉、59 節點、45.61%）；M=20（17 葉、33 節點、43.74%）；M=30（13 葉、25 節點、43.51%）。M=20 樹圖可用於說明規則，但不是分數最好的模型。樹必須依完整路徑解讀。

分類最佳值高於 ZeroR 約 15.09 個百分點，但仍有超過半數錯分；顯示遊戲特徵有一定辨識力，不能據以可靠預測個別遊戲。參數是在同一資料上比較，結果是探索性。正式泛化需獨立測試或巢狀驗證。

### 截圖索引

- 000350：離散化；word-image1–15：從使用者原始 1.docx 解出未改動的 15 張 PNG（含前處理、全部分類模型比較）。
- 001554：決策樹視覺化；001651：RF 重要性與評估。
- 001837、001948、002029、082012、002056：簡化樹實驗與視覺化。
- 分類 RF 重要性只保存收到的畫面範圍，若正式報告需要完整排名，補存文字輸出。
