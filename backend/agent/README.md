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
| `query_funnel` | 按商品类目/日期查转化漏斗及转化率 | category_id, stat_date |
| `query_trend` | 按小时/天查活跃趋势（PV/UV） | granularity, stat_date |
| `query_recommend` | 查用户 Top-N 商品推荐 | user_id, top_k |
| `query_anomaly_users` | 查异常高频用户 | threshold, stat_date |

## 对话链路

1. 用户提问（如“某类商品加购到购买的转化率是多少？”）
2. LLM 解析意图
3. 选择工具并提取参数
4. 调用后端查询函数
5. 将结果交给 LLM 生成自然语言回答
6. 若结果含数值序列，附加 `chart` 字段供前端渲染
