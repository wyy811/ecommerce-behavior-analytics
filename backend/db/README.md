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
| `hospital_summary` | Spark 聚合结果表 | facility_name, age_group, avg_los, total_charges, record_count, stat_year |
| `risk_prediction` | 再入院风险预测结果 | age_group, los, diagnosis_count, risk_score, risk_label |
| `chat_session` | 对话记录（可选） | session_id, role, content, created_at |

## 说明

- 建表脚本位于 [../../db](../../db/README.md)
- 连接串在 `config.py` 的 `DB_URL` 中配置
