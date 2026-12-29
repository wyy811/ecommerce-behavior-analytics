# frontend/src/api — 接口封装

统一封装 Axios 实例与后端接口调用。

## 目录结构（规划）

```
api/
└── request.ts    # Axios 封装
```

## 职责

- 创建 Axios 实例，统一 baseURL、超时与错误处理
- 封装看板、分析、对话接口调用方法
- 对话接口支持 SSE 流式响应（可选）

## 对接接口

| 方法 | 路径 |
| ---- | ---- |
| GET | `/api/dashboard/overview` |
| GET | `/api/dashboard/behavior-funnel` |
| GET | `/api/dashboard/activity-trend` |
| GET | `/api/analysis/anomaly` |
| GET | `/api/analysis/recommend` |
| POST | `/api/chat/query` |
