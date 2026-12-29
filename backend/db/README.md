# backend/db — 数据库模型

SQLAlchemy ORM 模型定义与数据库连接管理，对应 MySQL 8.0 中的业务表。

## 目录结构（规划）

```
db/
└── models.py    # SQLAlchemy 模型
```

## 数据表

| 表名 | 说明 | 关键字段 |
| ---- | ---- | -------- |
| `funnel_summary` | 转化漏斗聚合结果表 | category_id, pv_count, fav_count, cart_count, buy_count, pv_to_buy_rate, cart_to_buy_rate, stat_date |
| `active_trend` | 按小时/天活跃趋势表 | stat_date, stat_hour, pv_count, uv_count, total_actions |
| `recommendation` | ALS 协同过滤推荐结果表 | user_id, item_id, score, rank_no |
| `anomaly_user` | 异常高频用户表 | user_id, action_count, z_score, is_anomaly, stat_date |
| `chat_session` | 对话记录（可选） | session_id, role, content, created_at |

## 说明

- 建表脚本位于 [../../db](../../db/README.md)
- 连接串在 `config.py` 的 `DB_URL` 中配置
