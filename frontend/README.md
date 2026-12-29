# frontend — 前端工程

基于 Vue 3 + TypeScript + ECharts + Element Plus 构建数据看板与对话式分析界面。

## 目录结构（规划）

```
frontend/
├── package.json            # 依赖与脚本
├── src/
│   ├── views/              # 页面：Dashboard / Chat / Anomaly
│   ├── components/         # 通用组件与图表组件
│   ├── api/                # Axios 封装与接口调用
│   └── router/             # 路由配置
```

## 页面与路由

| 页面 | 路由 | 功能 |
| ---- | ---- | ---- |
| 数据看板 | `/dashboard` | 概览指标 + 转化漏斗图/柱状图/折线图 |
| AI 对话 | `/chat` | 自然语言提问 + 图表展示 |
| 异常分析 | `/anomaly` | 异常高频用户表格高亮 |

## 启动

```bash
cd frontend
npm install
npm run dev
```

## 依赖（规划）

`vue`、`typescript`、`echarts`、`element-plus`、`axios`、`vue-router`
