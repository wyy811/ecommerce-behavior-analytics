# backend/api/routers — 路由实现

各业务路由的具体实现文件。

## 文件清单（规划）

| 文件 | 职责 | 主要接口 |
| ---- | ---- | -------- |
| `dashboard.py` | 看板数据接口 | `GET /api/dashboard/overview`、`GET /api/dashboard/charges-by-age` |
| `analysis.py` | 分析接口 | `GET /api/analysis/anomaly` |
| `chat.py` | Agent 对话接口 | `POST /api/chat/query` |

## 接口示例

**GET `/api/dashboard/overview`**

```json
{
  "total_records": 2130000,
  "avg_los": 5.2,
  "total_charges": 1.2e10
}
```

**POST `/api/chat/query`**

请求体：

```json
{ "session_id": "abc123", "question": "某疾病平均费用是多少？" }
```

响应体：

```json
{
  "answer": "该疾病平均费用为 12345 元。",
  "chart": { "type": "bar", "data": [] }
}
```
