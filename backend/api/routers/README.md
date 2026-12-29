# backend/api/routers — 路由实现

各业务路由的具体实现文件。

## 文件清单（规划）

| 文件 | 职责 | 主要接口 |
| ---- | ---- | -------- |
| `dashboard.py` | 看板数据接口 | `GET /api/dashboard/overview`、`GET /api/dashboard/behavior-funnel`、`GET /api/dashboard/activity-trend` |
| `analysis.py` | 分析接口 | `GET /api/analysis/anomaly`、`GET /api/analysis/recommend` |
| `chat.py` | Agent 对话接口 | `POST /api/chat/query` |

## 接口示例

**GET `/api/dashboard/overview`**

```json
{
  "total_actions": 100000000,
  "active_users": 1000000,
  "total_items": 4000000,
  "pv_to_buy_rate": 0.021
}
```

**GET `/api/analysis/recommend?user_id=1001&top_k=10`**

返回该用户的 Top-N 推荐商品列表（item_id、score、rank_no）。

**POST `/api/chat/query`**

请求体：

```json
{ "session_id": "abc123", "question": "某类商品加购到购买的转化率是多少？" }
```

响应体：

```json
{
  "answer": "该类目加购到购买转化率为 32.5%。",
  "chart": { "type": "funnel", "data": [] }
}
```
