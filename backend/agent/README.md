# backend/agent — AI Agent 模块

基于 LangGraph + 智谱 GLM API 构建自然语言分析 Agent，采用状态图编排，限定只能调用预设工具，不自由生成 SQL，保证结果可控、可解释。

## 目录结构（规划）

```
agent/
├── graph.py    # LangGraph 状态图编排
└── tools.py    # Agent 工具定义
```

## 编排流程

```
用户提问 → 意图识别 → 工具选择 → 执行查询 → 结果格式化 → 返回
```

## 工具定义

| 工具名 | 功能 | 参数 |
| ------ | ---- | ---- |
| `query_avg_charges` | 按疾病/年龄段查平均费用 | disease, age_group |
| `query_los_trend` | 按年份查平均住院天数 | year |
| `query_anomaly` | 查异常费用记录 | threshold |
| `query_risk` | 查高风险预测结果 | age_group |

## 对话链路

1. 用户提问
2. LLM 解析意图
3. 选择工具并提取参数
4. 调用后端查询函数
5. 将结果交给 LLM 生成自然语言回答
6. 若结果含数值序列，附加 `chart` 字段供前端渲染
