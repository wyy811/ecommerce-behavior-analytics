# backend/spark — Spark 计算层

基于 PySpark 3.5（local 模式）的分布式聚合与 MLlib 计算层，读取清洗后的 CSV 并将结果写入 MySQL。

## 目录结构（规划）

```
spark/
└── jobs/
    ├── aggregate.py    # 聚合任务
    ├── anomaly.py      # Z-Score 异常检测
    └── risk_model.py   # 逻辑回归预测
```

## 任务说明

| 任务 | 输入 | 输出表 |
| ---- | ---- | ------ |
| 聚合任务 | `data/cleaned/*.csv` | `hospital_summary` |
| 异常检测 | 清洗后数据 | 异常费用记录（供前端高亮） |
| 风险预测 | 清洗后数据 | `risk_prediction` |

## 环境要求

- Python 3.10+、Java 11（Spark 依赖）
- 内存建议 8GB 以上（local 模式处理百万级数据）
- `SPARK_MASTER = "local[*]"`

具体任务说明见 [jobs/README.md](jobs/README.md)。
