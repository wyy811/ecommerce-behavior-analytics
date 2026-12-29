# data — 数据目录

存放数据源与各阶段数据产物，原始数据不随代码仓库提交（由使用者自行下载放置）。

## 目录约定（规划）

```
data/
├── raw/          # 原始 CSV（SPARCS 住院出院数据集）
├── cleaned/      # 清洗后 CSV
└── sample/       # 小样本测试数据
```

## 数据源

纽约州 SPARCS 住院出院数据集（公开），约 213 万条记录，CSV 格式。

## 核心字段

| 字段 | 类型 | 说明 |
| ---- | ---- | ---- |
| Facility Name | string | 医院名称 |
| Age Group | string | 年龄段 |
| Gender | string | 性别 |
| Race | string | 种族 |
| Diagnosis Description | string | 诊断描述 |
| Length of Stay | int | 住院天数 |
| Total Charges | float | 总费用 |
| Total Costs | float | 总成本 |
| Payment Typology 1 | string | 支付方式 |
| Emergency Department Indicator | string | 是否急诊 |

## 说明

- 原始 CSV 放 `raw/`，由 `backend/etl/clean.py` 清洗后输出至 `cleaned/`
- `sample/` 可放小样本数据用于本地调试
