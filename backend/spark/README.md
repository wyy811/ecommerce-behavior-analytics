# backend/spark — Spark 计算层

基于 PySpark 3.5（local 模式）的分布式聚合与 MLlib 计算层，读取清洗后的行为日志 CSV 并将结果写入 MySQL。

## 目录结构（规划）

```
spark/
└── jobs/
    ├── funnel.py            # 转化漏斗聚合
    ├── activity_trend.py    # 按小时/天活跃趋势
    ├── recommend_als.py     # ALS 商品协同过滤推荐
    └── anomaly.py           # Z-Score 异常高频用户检测
```

## 任务说明

| 任务 | 输入 | 输出表 |
| ---- | ---- | ------ |
| 转化漏斗聚合 | `data/cleaned/*.csv` | `funnel_summary` |
| 活跃趋势 | 清洗后数据 | `active_trend` |
| ALS 协同过滤推荐 | 清洗后数据 | `recommendation` |
| 异常检测 | 清洗后数据 | `anomaly_user` |

## 环境要求

- Python 3.10+、Java 11（Spark 依赖）
- 内存建议 8GB 以上（local 模式处理千万级行为数据）
- `SPARK_MASTER = "local[*]"`

具体任务说明见 [jobs/README.md](jobs/README.md)。
