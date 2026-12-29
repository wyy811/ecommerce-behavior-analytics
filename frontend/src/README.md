# frontend/src — 前端源码

前端核心源码目录，按页面、组件、接口、路由分层组织。

## 目录说明

| 目录 | 职责 | 文档 |
| ---- | ---- | ---- |
| `views/` | 页面级组件：Dashboard.vue、Chat.vue、Anomaly.vue | [views](views/README.md) |
| `components/` | 通用与图表组件：StatCard、FunnelChart、BarChart、LineChart、ChatBubble | [components](components/README.md) |
| `api/` | Axios 请求封装（request.ts）与接口调用 | [api](api/README.md) |
| `router/` | 路由配置：`/dashboard`、`/chat`、`/anomaly` | [router](router/README.md) |

## 说明

- 前端通过 REST / SSE 调用后端 `/api/*` 接口
- 对话响应含 `chart` 字段时，调用对应图表组件渲染（漏斗图/柱状图/折线图）
