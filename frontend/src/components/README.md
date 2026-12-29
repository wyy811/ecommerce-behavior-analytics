# frontend/src/components — 公共组件

可复用的指标展示、图表与对话组件。

## 组件清单（规划）

| 文件 | 职责 |
| ---- | ---- |
| `StatCard.vue` | 指标卡，展示总记录数、平均住院天数、总费用等 |
| `BarChart.vue` | ECharts 柱状图，如各年龄段平均费用 |
| `PieChart.vue` | ECharts 饼图，如支付方式分布 |
| `ChatBubble.vue` | 对话气泡，展示用户与助手消息 |

## 说明

- 图表组件基于 ECharts 封装
- 对话页根据响应中的 `chart` 字段选择对应图表组件渲染
