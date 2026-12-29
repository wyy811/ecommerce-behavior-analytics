# data — 数据目录

存放数据源与各阶段数据产物，原始数据不随代码仓库提交（由使用者自行下载放置）。

## 目录约定（规划）

```
data/
├── raw/          # 原始 CSV（电商用户行为数据集）
├── cleaned/      # 清洗后 CSV
└── sample/       # 小样本测试数据
```

## 数据源

淘宝用户行为数据集（阿里云天池公开数据集 UserBehavior，数据集编号 649），约 1 亿条用户行为记录，CSV 格式。

- 下载地址：<https://tianchi.aliyun.com/dataset/649>（文件 `UserBehavior.csv.zip`，905.80 MB）
- 完整下载、校验、放置说明见 [docs/dataset-download.md](../docs/dataset-download.md)
- 原始数据体积大，`data/raw/`、`data/cleaned/`、`data/sample/*.csv` 已在 `.gitignore` 中忽略，不随仓库提交

## 核心字段

| 字段 | 类型 | 说明 |
| ---- | ---- | ---- |
| user_id | int | 用户 ID |
| item_id | int | 商品 ID |
| category_id | int | 商品类目 ID |
| behavior_type | string | 行为类型（pv 浏览 / fav 收藏 / cart 加购 / buy 购买） |
| timestamp | int | 行为时间戳（秒级） |

## 说明

- 原始 CSV 放 `raw/`，由 `backend/etl/clean.py` 清洗后输出至 `cleaned/`
- `sample/` 可放小样本数据用于本地调试
- 业务故事线：浏览（pv）→ 收藏（fav）→ 加购（cart）→ 购买（buy）
