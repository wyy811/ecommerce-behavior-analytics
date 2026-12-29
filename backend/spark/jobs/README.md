# backend/spark/jobs — Spark 任务

## 文件清单（规划）

| 文件 | 任务 | 说明 |
| ---- | ---- | ---- |
| `aggregate.py` | 聚合任务 | 按医院 + 年龄段聚合平均住院天数、总费用、记录数，写入 `hospital_summary` |
| `anomaly.py` | 异常检测 | 对 `Total Charges` 按诊断分组计算 Z-Score，`\|Z\| > 3` 标记为异常 |
| `risk_model.py` | 再入院风险模型 | Spark MLlib `LogisticRegression`，输出 `risk_score`（0–1），阈值 0.5 划分高/低风险，写入 `risk_prediction` |

## 聚合任务示例

```python
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("aggregate").master("local[*]").getOrCreate()
df = spark.read.csv("data/cleaned/*.csv", header=True, inferSchema=True)

result = (df.groupBy("Facility Name", "Age Group")
            .agg(F.avg("Length of Stay").alias("avg_los"),
                 F.sum("Total Charges").alias("total_charges"),
                 F.count("*").alias("record_count")))

result.write.jdbc(url=JDBC_URL, table="hospital_summary", mode="overwrite", properties=PROPS)
```

## 风险模型特征

- 年龄段（独热编码）
- 住院天数
- 诊断数量
- 是否急诊

## 运行

```bash
python spark/jobs/aggregate.py
python spark/jobs/anomaly.py
python spark/jobs/risk_model.py
```
