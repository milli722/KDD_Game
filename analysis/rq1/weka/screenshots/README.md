# Weka Explorer 截圖

## RQ1-1 發售當月熱度

目標為 Avg_viewers_m0，使用 CorrelationAttributeEval 與 ReliefFAttributeEval 搭配 Ranker。每種方法各有排名上半部與下半部。

| 方法 | 上半部 | 下半部 |
|---|---|---|
| Correlation | [截圖](rq1-1-m0-correlation-top.webp) | [截圖](rq1-1-m0-correlation-bottom.webp) |
| ReliefF | [截圖](rq1-1-m0-relieff-top.webp) | [截圖](rq1-1-m0-relieff-bottom.webp) |

Correlation 的分數表示相關程度，方向需另查有正負號的相關係數或分組統計。ReliefF 分數表示特徵評估權重，負值不能解讀為觀眾人數下降。兩者均為探索性分析。
