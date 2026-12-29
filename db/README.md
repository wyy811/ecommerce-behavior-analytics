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
| `hospital_summary` | 聚合结果表：facility_name、age_group、avg_los、total_charges、record_count、stat_year |
| `risk_prediction` | 再入院风险预测结果：age_group、los、diagnosis_count、risk_score、risk_label |
| `chat_session` | 对话记录（可选）：session_id、role、content、created_at |

## 说明

- 对应的 ORM 模型位于 [../backend/db](../backend/db/README.md)
