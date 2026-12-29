# frontend/src/router — 路由配置

基于 vue-router 的页面路由定义。

## 路由规划

| 路径 | 页面 | 组件 |
| ---- | ---- | ---- |
| `/dashboard` | 数据看板 | `views/Dashboard.vue` |
| `/chat` | AI 对话 | `views/Chat.vue` |
| `/anomaly` | 异常分析 | `views/Anomaly.vue` |

## 说明

- 默认首页建议重定向至 `/dashboard`
- 页面组件位于 [../views](../views/README.md)
