# backend/spark/jobs — Spark 任务

## 文件清单（规划）

| 文件 | 任务 | 说明 |
| ---- | ---- | ---- |
| `funnel.py` | 转化漏斗聚合 | 按商品类目统计浏览→收藏→加购→购买各环节行为数，计算 `pv_to_buy_rate`、`cart_to_buy_rate`，写入 `funnel_summary` |
| `activity_trend.py` | 活跃趋势 | 按小时/天统计 PV、UV（`countDistinct user_id`）与行为总数，写入 `active_trend` |
| `recommend_als.py` | ALS 协同过滤推荐 | 按行为加权（pv=1、fav=2、cart=3、buy=4）构建隐式反馈矩阵，用 MLlib `ALS` 生成每个用户的 Top-N 推荐，写入 `recommendation` |
| `anomaly.py` | 异常高频用户检测 | 按天统计用户行为次数并计算 Z-Score，`\|Z\| > 3` 标记为异常高频用户，写入 `anomaly_user` |

## 转化漏斗聚合示例

```python
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("funnel").master("local[*]").getOrCreate()
df = spark.read.csv("data/cleaned/*.csv", header=True, inferSchema=True)

funnel = (df.groupBy("category_id", "behavior_type").count()
            .groupBy("category_id")
            .pivot("behavior_type", ["pv", "fav", "cart", "buy"])
            .sum("count"))

funnel = (funnel.withColumn("pv_to_buy_rate", F.col("buy") / F.col("pv"))
                .withColumn("cart_to_buy_rate", F.col("buy") / F.col("cart")))

funnel.write.jdbc(url=JDBC_URL, table="funnel_summary", mode="overwrite", properties=PROPS)
```

## ALS 推荐要点

- 模型：Spark MLlib `ALS`（交替最小二乘），设置 `rank`、`regParam`、`maxIter`，`coldStartStrategy="drop"`
- 输出：`user_id`、`item_id`、`score`、`rank_no`（Top-N）
- 注意：新用户/新商品冷启动问题，可结合热门商品兜底

## 运行

```bash
python spark/jobs/funnel.py
python spark/jobs/activity_trend.py
python spark/jobs/recommend_als.py
python spark/jobs/anomaly.py
```
