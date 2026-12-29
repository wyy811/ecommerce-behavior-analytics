# frontend/src/views — 页面视图

各功能页面组件。

## 页面清单（规划）

| 文件 | 路由 | 功能 |
| ---- | ---- | ---- |
| `Dashboard.vue` | `/dashboard` | 概览指标卡 + 转化漏斗图/柱状图/活跃趋势折线图 |
| `Chat.vue` | `/chat` | 自然语言提问 + 回答文本 + 图表展示 |
| `Anomaly.vue` | `/anomaly` | 异常高频用户表格高亮展示 |

## 对话交互链路

1. 用户输入 → `POST /api/chat/query`
2. 渲染回答文本（ChatBubble）
3. 若响应含 `chart`，调用对应图表组件渲染（漏斗图/柱状图/折线图）
4. 可使用 SSE 实现流式回答（可选）
