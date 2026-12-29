# db — 数据库脚本

MySQL 8.0 建库建表与初始化脚本。

## 目录结构（规划）

```
db/
└── init.sql    # 数据库初始化脚本
```

## 初始化

```bash
mysql -u root -p < db/init.sql
```

## 表设计

| 表名 | 说明 |
| ---- | ---- |
| `funnel_summary` | 转化漏斗聚合结果表：category_id、pv_count、fav_count、cart_count、buy_count、pv_to_buy_rate、cart_to_buy_rate、stat_date |
| `active_trend` | 活跃趋势表：stat_date、stat_hour、pv_count、uv_count、total_actions |
| `recommendation` | ALS 推荐结果表：user_id、item_id、score、rank_no |
| `anomaly_user` | 异常高频用户表：user_id、action_count、z_score、is_anomaly、stat_date |
| `chat_session` | 对话记录（可选）：session_id、role、content、created_at |

## 说明

- 数据库名：`ecommerce`
- 对应的 ORM 模型位于 [../backend/db](../backend/db/README.md)
