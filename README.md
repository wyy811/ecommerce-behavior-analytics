# healthai
# 医疗大数据智能分析平台 — 开发文档

> 版本：v1.0  
> 适用场景：计算机考研复试项目  
> 技术栈：Vue 3 + FastAPI + Spark + LangGraph + MySQL

---

## 1. 项目概述

### 1.1 项目背景

医疗住院数据具有数据量大、维度多、分析需求灵活的特点。传统静态报表难以满足“自然语言提问→自动计算→图表返回”的交互式分析需求。本项目构建一个覆盖数据清洗、分布式计算、智能问答与可视化展示的全链路平台。

### 1.2 项目目标

- 完成百万级医疗住院数据的清洗与入库
- 基于 Spark 实现多维度聚合分析与机器学习预测
- 基于 LangGraph 构建自然语言分析 Agent
- 基于 Vue 3 实现数据看板与对话式分析界面

### 1.3 技术栈总览

| 层次   | 技术选型                                    | 说明               |
| ------ | ------------------------------------------- | ------------------ |
| 前端   | Vue 3 + TypeScript + ECharts + Element Plus | 看板与对话界面     |
| 后端   | Python 3.10 + FastAPI + SQLAlchemy          | RESTful API        |
| 大数据 | PySpark 3.5（local 模式）                   | 分布式聚合与 MLlib |
| AI     | LangGraph + 智谱 GLM API                    | Agent 编排         |
| 数据库 | MySQL 8.0                                   | 结果与元数据存储   |
| 缓存   | Redis（可选）                               | 查询结果缓存       |

---

## 2. 系统架构

### 2.1 总体架构图

```
┌─────────────────────────────────────────────┐
│                  前端 Vue 3                  │
│   数据看板 │ AI 对话页 │ 图表渲染(ECharts)    │
└──────────────────┬──────────────────────────┘
                   │ REST / SSE
┌──────────────────▼──────────────────────────┐
│               后端 FastAPI                   │
│  数据接口 │ 分析接口 │ Agent 对话接口          │
└──────┬───────────────┬──────────────────────┘
       │               │
┌──────▼──────┐  ┌─────▼──────────────┐
│  Spark 计算层 │  │  LangGraph Agent 层 │
│  聚合/MLlib  │  │  工具调用/多轮对话   │
└──────┬──────┘  └─────┬──────────────┘
       │               │
┌──────▼───────────────▼──────────────────────┐
│        MySQL（结果表） + Redis（缓存）        │
└─────────────────────────────────────────────┘
                   ▲
                   │ 离线ETL
┌──────────────────┴──────────────────────────┐
│       原始 CSV 数据（SPARCS 公开数据集）       │
└─────────────────────────────────────────────┘
```

### 2.2 模块划分

| 模块           | 职责                    | 关键文件               |
| -------------- | ----------------------- | ---------------------- |
| ETL 模块       | CSV 清洗、校验、入库    | `etl/clean.py`         |
| Spark 分析模块 | 聚合、异常检测、ML 预测 | `spark/jobs/*.py`      |
| Agent 模块     | 自然语言→工具调用→结果  | `agent/graph.py`       |
| API 模块       | 对外接口                | `api/routers/*.py`     |
| 前端模块       | 看板与对话              | `frontend/src/views/*` |

---

## 3. 数据设计

### 3.1 数据源

纽约州 SPARCS 住院出院数据集（公开），约 213 万条记录，CSV 格式。

核心字段：

| 字段                           | 类型   | 说明     |
| ------------------------------ | ------ | -------- |
| Facility Name                  | string | 医院名称 |
| Age Group                      | string | 年龄段   |
| Gender                         | string | 性别     |
| Race                           | string | 种族     |
| Diagnosis Description          | string | 诊断描述 |
| Length of Stay                 | int    | 住院天数 |
| Total Charges                  | float  | 总费用   |
| Total Costs                    | float  | 总成本   |
| Payment Typology 1             | string | 支付方式 |
| Emergency Department Indicator | string | 是否急诊 |

### 3.2 数据库表设计

**表 1：`hospital_summary`（聚合结果表）**

| 字段          | 类型         | 说明         |
| ------------- | ------------ | ------------ |
| id            | BIGINT PK    | 主键         |
| facility_name | VARCHAR(255) | 医院         |
| age_group     | VARCHAR(50)  | 年龄段       |
| avg_los       | FLOAT        | 平均住院天数 |
| total_charges | DOUBLE       | 总费用       |
| record_count  | INT          | 记录数       |
| stat_year     | INT          | 年份         |

**表 2：`risk_prediction`（再入院风险预测结果）**

| 字段            | 类型        | 说明          |
| --------------- | ----------- | ------------- |
| id              | BIGINT PK   | 主键          |
| age_group       | VARCHAR(50) | 年龄段        |
| los             | INT         | 住院天数      |
| diagnosis_count | INT         | 诊断数量      |
| risk_score      | FLOAT       | 预测风险分    |
| risk_label      | VARCHAR(10) | 高风险/低风险 |

**表 3：`chat_session`（对话记录，可选）**

| 字段       | 类型        | 说明           |
| ---------- | ----------- | -------------- |
| id         | BIGINT PK   | 主键           |
| session_id | VARCHAR(64) | 会话 ID        |
| role       | VARCHAR(20) | user/assistant |
| content    | TEXT        | 内容           |
| created_at | DATETIME    | 时间           |

### 3.3 ETL 清洗规则

- 去除 `Total Charges`、`Length of Stay` 为空或负值的记录
- 统一 `Age Group` 格式（如 `18-29`）
- 诊断描述去首尾空格，过滤空串
- 输出清洗后 CSV 至 `data/cleaned/`

---

## 4. 后端开发

### 4.1 目录结构

```
backend/
├── main.py                 # FastAPI 入口
├── config.py               # 配置（DB、API Key）
├── api/
│   └── routers/
│       ├── dashboard.py    # 看板数据接口
│       ├── analysis.py     # 分析接口
│       └── chat.py         # Agent 对话接口
├── etl/
│   └── clean.py            # 数据清洗
├── spark/
│   └── jobs/
│       ├── aggregate.py    # 聚合任务
│       ├── anomaly.py      # Z-Score 异常检测
│       └── risk_model.py   # 逻辑回归预测
├── agent/
│   ├── graph.py            # LangGraph 编排
│   └── tools.py            # Agent 工具定义
└── db/
    └── models.py           # SQLAlchemy 模型
```

### 4.2 核心接口定义

**GET `/api/dashboard/overview`**  
返回总记录数、平均住院天数、总费用等概览指标。

响应示例：

```json
{
  "total_records": 2130000,
  "avg_los": 5.2,
  "total_charges": 1.2e10
}
```

**GET `/api/dashboard/charges-by-age`**  
返回各年龄段平均费用，用于柱状图。

**GET `/api/analysis/anomaly`**  
返回 Z-Score 异常检测结果（费用异常记录）。

**POST `/api/chat/query`**  
请求体：

```json
{ "session_id": "abc123", "question": "某疾病平均费用是多少？" }
```

响应体：

```json
{
  "answer": "该疾病平均费用为 12345 元。",
  "chart": { "type": "bar", "data": [...] }
}
```

### 4.3 Spark 聚合任务示例

```python
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("aggregate").master("local[*]").getOrCreate()
df = spark.read.csv("data/cleaned/*.csv", header=True, inferSchema=True)

result = (df.groupBy("Facility Name", "Age Group")
            .agg(F.avg("Length of Stay").alias("avg_los"),
                 F.sum("Total Charges").alias("total_charges"),
                 F.count("*").alias("record_count")))

result.write.jdbc(url=JDBC_URL, table="hospital_summary", mode="overwrite", properties=PROPS)
```

### 4.4 再入院风险模型

- 特征：年龄段（独热编码）、住院天数、诊断数量、是否急诊
- 模型：Spark MLlib `LogisticRegression`
- 输出：`risk_score`（0–1）与阈值 0.5 划分为高/低风险
- 写入 `risk_prediction` 表

### 4.5 异常检测

对 `Total Charges` 按诊断分组计算 Z-Score，`|Z| > 3` 标记为异常，结果供前端高亮展示。

---

## 5. AI Agent 设计

### 5.1 编排思路

使用 LangGraph 构建状态图，节点包含：

```
用户提问 → 意图识别 → 工具选择 → 执行查询 → 结果格式化 → 返回
```

### 5.2 工具定义（受限调用，避免自由生成 SQL）

| 工具名              | 功能                    | 参数               |
| ------------------- | ----------------------- | ------------------ |
| `query_avg_charges` | 按疾病/年龄段查平均费用 | disease, age_group |
| `query_los_trend`   | 按年份查平均住院天数    | year               |
| `query_anomaly`     | 查异常费用记录          | threshold          |
| `query_risk`        | 查高风险预测结果        | age_group          |

Agent 只能调用上述工具，不允许自由生成 SQL，保证结果可控、可解释。

### 5.3 对话链路

1. 用户提问 → 2. LLM 解析意图 → 3. 选择工具并提取参数 → 4. 调用后端查询函数 → 5. 将结果交给 LLM 生成自然语言回答 → 6. 若结果含数值序列，附加 `chart` 字段供前端渲染

### 5.4 关键代码骨架

```python
from langgraph.graph import StateGraph, END

def build_graph():
    g = StateGraph(AgentState)
    g.add_node("intent", intent_node)
    g.add_node("tool", tool_node)
    g.add_node("format", format_node)
    g.set_entry_point("intent")
    g.add_edge("intent", "tool")
    g.add_edge("tool", "format")
    g.add_edge("format", END)
    return g.compile()
```

---

## 6. 前端开发

### 6.1 页面结构

| 页面     | 路由         | 功能                          |
| -------- | ------------ | ----------------------------- |
| 数据看板 | `/dashboard` | 概览指标 + 柱状图/饼图/折线图 |
| AI 对话  | `/chat`      | 自然语言提问 + 图表展示       |
| 异常分析 | `/anomaly`   | 异常记录表格高亮              |

### 6.2 组件划分

```
src/
├── views/
│   ├── Dashboard.vue
│   ├── Chat.vue
│   └── Anomaly.vue
├── components/
│   ├── StatCard.vue        # 指标卡
│   ├── BarChart.vue        # ECharts 柱状图
│   ├── PieChart.vue        # 饼图
│   └── ChatBubble.vue      # 对话气泡
└── api/
    └── request.ts          # Axios 封装
```

### 6.3 图表渲染示例

```vue
<template>
  <div ref="chartRef" style="height: 360px"></div>
</template>

<script setup lang="ts">
import * as echarts from 'echarts'
import { onMounted, ref } from 'vue'

const chartRef = ref()
onMounted(() => {
  const chart = echarts.init(chartRef.value)
  chart.setOption({
    xAxis: { type: 'category', data: ['18-29', '30-44', '45-64', '65+'] },
    yAxis: { type: 'value' },
    series: [{ type: 'bar', data: [12000, 15000, 18000, 22000] }]
  })
})
</script>
```

### 6.4 对话交互

- 用户输入 → POST `/api/chat/query` → 渲染回答文本
- 若响应含 `chart`，调用对应图表组件渲染
- 使用 SSE 可选实现流式回答

---

## 7. 部署与运行

### 7.1 环境要求

- Python 3.10+、Node.js 18+、MySQL 8.0、Java 11（Spark 依赖）
- 内存建议 8GB 以上（local 模式处理百万级数据）

### 7.2 启动步骤

```bash
# 1. 数据库初始化
mysql -u root -p < db/init.sql

# 2. 后端依赖
cd backend && pip install -r requirements.txt

# 3. 数据清洗与入库
python etl/clean.py
python spark/jobs/aggregate.py
python spark/jobs/risk_model.py

# 4. 启动后端
uvicorn main:app --reload --port 8000

# 5. 前端
cd frontend && npm install && npm run dev
```

### 7.3 配置项（`config.py`）

```python
DB_URL = "mysql+pymysql://root:password@localhost:3306/medical"
GLM_API_KEY = "your-api-key"
SPARK_MASTER = "local[*]"
```

---

## 8. 复试讲述要点

### 8.1 项目陈述模板（STAR）

- **背景**：医疗数据量大、维度多，静态报表无法满足灵活查询
- **任务**：负责 Spark 计算层与 Agent 对接
- **方法**：Spark 聚合 + MLlib 逻辑回归 + LangGraph 工具调用编排
- **结果**：单机 local 模式处理百万级数据，对话式分析自动出图
- **反思**：后续可加 Redis 缓存减少重复计算

### 8.2 高频追问与回答

| 追问                         | 回答要点                                                    |
| ---------------------------- | ----------------------------------------------------------- |
| 为什么用 Spark 不用 Pandas？ | 百万级数据 Pandas 内存吃紧，Spark 分布式聚合与 MLlib 更合适 |
| Agent 如何防止胡编？         | LangGraph 限定只能调用预设工具，不自由生成 SQL              |
| 逻辑回归特征有哪些？         | 年龄段独热、住院天数、诊断数量、是否急诊                    |
| Z-Score 阈值为何取 3？       | 正态分布下 3σ 外概率约 0.3%，兼顾敏感度与误报               |
| 为什么选 LangGraph？         | 状态图编排可追溯每步，比直接调 API 更可控                   |

### 8.3 避坑提醒

- 不要把开源项目整体照搬，需自己跑通 ETL 与 Spark 聚合
- 能把一条链路（提问→工具→查询→图表）讲透即可
- 提前准备特征列、阈值选择理由等细节

---

## 9. 开发排期建议

| 阶段    | 内容                             | 建议时长 |
| ------- | -------------------------------- | -------- |
| 第 1 周 | 数据下载、ETL 清洗、MySQL 建表   | 3–4 天   |
| 第 2 周 | Spark 聚合 + 异常检测 + 风险模型 | 4–5 天   |
| 第 3 周 | FastAPI 接口 + LangGraph Agent   | 4–5 天   |
| 第 4 周 | Vue 前端看板与对话页             | 4–5 天   |
| 第 5 周 | 联调、压测、复试话术准备         | 3–4 天   |

---

## 10. 附录

### 10.1 依赖清单（后端 `requirements.txt`）

```
fastapi
uvicorn
sqlalchemy
pymysql
pyspark
langgraph
langchain-openai
pandas
```

### 10.2 依赖清单（前端 `package.json` 关键项）

```
vue
typescript
echarts
element-plus
axios
vue-router
```

### 10.3 数据目录约定

```
data/
├── raw/          # 原始 CSV
├── cleaned/      # 清洗后 CSV
└── sample/       # 小样本测试数据
```
