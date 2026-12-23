# 關聯規則（RQ3 主分析）

## 目的與 Weka 步驟

找出「遊戲具有哪些特徵」→「屬於高／低觀看熱度」的關聯，而不是單純找常一起出現的遊戲標籤。

1. 使用 m0 855 筆、56 個 yes/no 特徵＋三組熱度。
2. Apriori CAR 探索耗時，曾使用 lowerBoundMinSupport 0.2、confidence 0.6，另有一次嘗試回傳無規則；調整支援度時須注意高熱度僅占 1/3。改用 FP-Growth 以減少候選項集生成。
3. 高熱門：MergeManyValues 合併低、中為非高，保留高值在第 2 個 nominal value。
4. 低熱門：從原始三組資料重新開始，MergeManyValues 合併中、高為 not_low；SwapValues 將低熱度調成第 2 個值，不能直接把 FP-Growth positiveIndex 改成 1，否則所有特徵的 no 都會成為正值。
5. Associate → FPGrowth；positiveIndex=2、maxNumberOfItems=3、metricType=Lift、minMetric=1.2、delta=0.05，lowerBoundMinSupport=0.03 或 0.05，rulesMustContain=Avg_viewers_m0。啟用 findAllRulesForSupportLevel 才列出該門檻全部規則。低 5% 原始指令：
   `weka.associations.FPGrowth -P 2 -I 3 -N 100 -T 1 -C 1.2 -D 0.05 -U 1.0 -M 0.05 -S -rules Avg_viewers_m0`
6. Weka 的 rulesMustContain 僅要求規則包含目標欄位，並不限 RHS；因此保留右側只有目標熱度、左側只有遊戲特徵的規則作主結果。

## 原始輸出與整理

| 實驗 | Weka 顯示 / 保留規則 | 萃取後的目標規則 |
|---|---|---|
| [一般 FP-Growth](raw/generic.txt) | 294，原文僅 top 100 | 探索用，不作主結果 |
| [高熱門 3%](raw/high03.txt) | 254 條原文全部 | [46 條](high03_target_rules.csv) |
| [低熱門 3%](raw/low03.txt) | 184，原文截到第 183 條 | [可由貼文取得的 24 條](low03_target_rules.csv) |
| [低熱門 5%](raw/low05.txt) | 62 條完整原文 | [12 條](low05_target_rules.csv) |
| 高熱門 5% | 由高 3% 規則篩選，並非另一次 Weka 執行 | [27 條](high05_refiltered_target_rules.csv) |

[原始操作截圖](screenshots/) · [規則萃取程式](filter_rules.py)

## 共同門檻 5%：代表性規則

Support=同時符合前件與後件的筆數 / 855；Confidence=同時符合筆數 / 符合前件筆數；Lift=Confidence / (285/855)，三組熱度基準皆 33.33%。以下採精確筆數計算，不用 Weka 顯示的四捨五入小數。

| 前件 | 後件 | 共同/前件筆數 | Support | Confidence | Lift |
|---|---|---:|---:|---:|---:|
| 第三人稱＋開放世界 | 高 | 50/95 | 5.85% | 52.63% | 1.58 |
| 第三人稱＋射擊 | 高 | 43/83 | 5.03% | 51.81% | 1.55 |
| 第三人稱＋RPG | 高 | 71/138 | 8.30% | 51.45% | 1.54 |
| 動作＋開放世界 | 高 | 58/115 | 6.78% | 50.43% | 1.51 |
| 單人＋開放世界 | 高 | 63/128 | 7.37% | 49.22% | 1.48 |
| 冒險＋益智 | 低 | 46/92 | 5.38% | 50.00% | 1.50 |
| 益智 | 低 | 52/105 | 6.08% | 49.52% | 1.49 |
| 單人＋益智 | 低 | 50/101 | 5.85% | 49.50% | 1.49 |
| 冒險＋獨立遊戲 | 低 | 102/208 | 11.93% | 49.04% | 1.47 |
| 獨立遊戲 | 低 | 137/296 | 16.02% | 46.28% | 1.39 |

3% 的較少見高熱門組合：冒險＋潛行（33/47，70.21%，lift 2.11）、單人＋潛行（33/53，62.26%，lift 1.87）、動作＋潛行（35/57，61.40%，lift 1.84）。較高 lift 但樣本小，故 3% 作探索補充。

注意：遊戲可有多個標籤，規則彼此重疊。高低各占三分之一是離散化結果，不代表外部市場熱門占比；關聯不代表因果。高 5% 是由已保存的 254 條高 3% 規則依精確 support 和 lift 篩選，若老師一定要求 Weka 5% 畫面，再以相同設定補跑即可。低 3% 最末一條未取得，不影響現有低 5% 完整實驗。
