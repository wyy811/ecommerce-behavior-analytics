# frontend/src/components — 公共组件

可复用的指标展示、图表与对话组件。

## 组件清单（规划）

| 文件 | 职责 |
| ---- | ---- |
| `StatCard.vue` | 指标卡，展示总行为数、活跃用户数、转化率等 |
| `FunnelChart.vue` | ECharts 转化漏斗图，展示浏览→收藏→加购→购买各环节转化 |
| `BarChart.vue` | ECharts 柱状图，如各类目行为数对比 |
| `LineChart.vue` | ECharts 折线图，展示按小时/天的活跃趋势（PV、UV） |
| `ChatBubble.vue` | 对话气泡，展示用户与助手消息 |

## 说明

- 图表组件基于 ECharts 封装
- 对话页根据响应中的 `chart` 字段选择对应图表组件渲染
