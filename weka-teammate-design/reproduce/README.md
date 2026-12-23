# 重現步驟

[← 回總覽](../README.md)

需要 Windows、Weka 3.8.7、JDK 和 Python（pandas、scikit-learn、mlxtend、matplotlib）。Weka 輸入檔（`.arff`）沒有放進 repo，由步驟 1、3 產生。

先 clone [隊友的 repo](https://github.com/willy1236/dm-final-game-popularity)，把處理後的 CSV 放進它的 `data/processed/`，並解壓縮 `weka_analysis.zip`。建立 `inputs`、`outputs` 資料夾後依序執行：

| 步驟 | 程式 | 做什麼 |
|---|---|---|
| 1 | `make_inputs.py <隊友repo> inputs` | 產生分類與分群的輸入檔 |
| 2 | `Run.java`：`Run inputs outputs stage1` | 跑分類、分群、特徵排序 |
| 3 | `after_cluster.py <隊友repo> <解壓縮資料夾> inputs outputs` | 計算穩定度、產生關聯規則輸入檔 |
| 4 | `Run.java`：`Run inputs outputs stage2` | 跑 Apriori |
| 5 | `Shot.java`：`Shot inputs screenshots outputs/gui capture.ps1 <組別>` | 在 Weka Explorer 執行並截圖 |
| 6 | `check_gui.py outputs` | 核對截圖結果和批次結果相同（34 項全部通過） |
| 7 | `Viz.java`：`Viz inputs viz capture.ps1 <trees／cluster／features／curves>` | 產生第 6 頁的視覺化圖（`trees` 要加 `-Dsun.java2d.uiScale=1`） |

第 1 個月簡化版 J48（[month1_J48_simple.txt](weka-output/month1_J48_simple.txt)）的設定是 `J48 -C 0.25 -M 10`，訓練與測試檔同 `month1`。

步驟 5 的組別：`cluster`、`rules`、`month1`、`month3`、`team430`、`team388`。

編譯範例：

```powershell
javac -encoding UTF-8 -cp "C:\Program Files\Weka-3-8-7\weka.jar" -d classes Run.java Shot.java
```

執行範例：

```powershell
java --add-opens=java.base/java.lang=ALL-UNNAMED -cp "classes;C:\Program Files\Weka-3-8-7\weka.jar" Run inputs outputs stage1
```
