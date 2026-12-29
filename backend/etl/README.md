# backend/etl — 数据清洗（ETL）

将原始电商用户行为日志 CSV 清洗、校验后输出至 `data/cleaned/`，供 Spark 任务读取。

## 目录结构（规划）

```
etl/
└── clean.py    # 数据清洗
```

## 清洗规则

- 去除 `user_id`、`item_id`、`behavior_type`、`timestamp` 为空或重复的记录
- `behavior_type` 仅保留 `pv`、`fav`、`cart`、`buy` 四类合法行为
- 将秒级 `timestamp` 转换为 datetime，并拆分 `stat_date` 与 `stat_hour`
- 过滤时间范围之外或明显异常的记录
- 输出清洗后 CSV 至 `data/cleaned/`

## 数据源

淘宝用户行为数据集（阿里云天池公开数据集 UserBehavior），约 1 亿条用户行为记录，原始 CSV 存放于 `data/raw/`。

核心字段：`user_id`、`item_id`、`category_id`、`behavior_type`、`timestamp`。

## 运行

```bash
python etl/clean.py
```
