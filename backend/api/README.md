# backend/api — API 接口层

FastAPI 路由层，按业务域划分为看板、分析、对话三组接口，统一挂载在 `/api` 前缀下。

## 目录结构（规划）

```
api/
└── routers/
    ├── dashboard.py    # 看板数据接口
    ├── analysis.py     # 分析接口
    └── chat.py         # Agent 对话接口
```

## 接口总览

| 方法 | 路径 | 说明 |
| ---- | ---- | ---- |
| GET | `/api/dashboard/overview` | 总行为数、活跃用户数、商品数、整体转化率等概览指标 |
| GET | `/api/dashboard/behavior-funnel` | 浏览→收藏→加购→购买各环节行为数与转化率 |
| GET | `/api/dashboard/activity-trend` | 按小时/天的活跃趋势（PV、UV） |
| GET | `/api/analysis/anomaly` | Z-Score 异常高频用户检测结果 |
| GET | `/api/analysis/recommend` | 用户 Top-N 商品推荐（ALS） |
| POST | `/api/chat/query` | Agent 自然语言问答 |

## 说明

- 路由实现位于 [routers](routers/README.md)
- 数据库模型位于 [../db](../db/README.md)
- Agent 能力位于 [../agent](../agent/README.md)
