# backend/etl — 数据清洗（ETL）

将原始 SPARCS 住院数据 CSV 清洗、校验后输出至 `data/cleaned/`，供 Spark 任务读取。

## 目录结构（规划）

```
etl/
└── clean.py    # 数据清洗
```

## 清洗规则

- 去除 `Total Charges`、`Length of Stay` 为空或负值的记录
- 统一 `Age Group` 格式（如 `18-29`）
- 诊断描述去首尾空格，过滤空串
- 输出清洗后 CSV 至 `data/cleaned/`

## 数据源

纽约州 SPARCS 住院出院数据集（公开），约 213 万条记录，原始 CSV 存放于 `data/raw/`。

## 运行

```bash
python etl/clean.py
```
