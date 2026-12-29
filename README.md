# 基于 Spark 与 LLM Agent 的电商用户行为分析平台 — 开发文档

> 版本：v1.0  
> 适用场景：计算机考研复试项目  
> 技术栈：Vue 3 + FastAPI + Spark + LangGraph + MySQL

---

## 1. 项目概述

### 1.1 项目背景

电商平台沉淀了海量用户行为日志（浏览、收藏、加购、购买），数据量大、字段干净、业务故事线清晰（浏览→收藏→加购→购买）。传统静态报表难以满足“自然语言提问→自动计算→图表返回”的交互式分析需求。本项目构建一个覆盖数据清洗、分布式计算、智能问答与可视化展示的全链路平台。

### 1.2 项目目标

- 完成千万级电商用户行为数据的清洗与入库
- 基于 Spark 实现转化漏斗聚合、按小时/天活跃趋势分析、ALS 协同过滤推荐与 Z-Score 异常高频用户检测
- 基于 LangGraph 构建自然语言分析 Agent
- 基于 Vue 3 实现数据看板与对话式分析界面

### 1.3 技术栈总览

| 层次   | 技术选型                                    | 说明                         |
| ------ | ------------------------------------------- | ---------------------------- |
| 前端   | Vue 3 + TypeScript + ECharts + Element Plus | 看板与对话界面               |
| 后端   | Python 3.10 + FastAPI + SQLAlchemy          | RESTful API                  |
| 大数据 | PySpark 3.5（local 模式）                   | 漏斗聚合、ALS 推荐、异常检测 |
| AI     | LangGraph + 智谱 GLM API                    | Agent 编排                   |
| 数据库 | MySQL 8.0                                   | 结果与元数据存储             |
| 缓存   | Redis（可选）                               | 查询结果缓存                 |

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
│ 漏斗/趋势/ALS │  │  工具调用/多轮对话   │
│  /Z-Score   │  └─────┬──────────────┘
└──────┬──────┘        │
       │               │
┌──────▼───────────────▼──────────────────────┐
│        MySQL（结果表） + Redis（缓存）        │
└─────────────────────────────────────────────┘
                   ▲
                   │ 离线ETL
┌──────────────────┴──────────────────────────┐
│   原始 CSV 数据（淘宝用户行为数据集 UserBehavior）│
└─────────────────────────────────────────────┘
```

### 2.2 模块划分

| 模块           | 职责                                    | 关键文件               |
| -------------- | --------------------------------------- | ---------------------- |
| ETL 模块       | CSV 清洗、校验、入库                    | `etl/clean.py`         |
| Spark 分析模块 | 转化漏斗、活跃趋势、ALS 推荐、异常检测   | `spark/jobs/*.py`      |
| Agent 模块     | 自然语言→工具调用→结果                  | `agent/graph.py`       |
| API 模块       | 对外接口                                | `api/routers/*.py`     |
| 前端模块       | 看板与对话                              | `frontend/src/views/*` |

---

## 3. 数据设计

### 3.1 数据源

淘宝用户行为数据集（阿里云天池公开数据集 UserBehavior），约 1 亿条用户行为记录，CSV 格式。

核心字段：

| 字段          | 类型   | 说明                                       |
| ------------- | ------ | ------------------------------------------ |
| user_id       | int    | 用户 ID                                    |
| item_id       | int    | 商品 ID                                    |
| category_id   | int    | 商品类目 ID                                |
| behavior_type | string | 行为类型（pv 浏览 / fav 收藏 / cart 加购 / buy 购买） |
| timestamp     | int    | 行为时间戳（秒级）                         |

### 3.2 数据库表设计

**表 1：`funnel_summary`（转化漏斗聚合结果表）**

| 字段             | 类型      | 说明                       |
| ---------------- | --------- | -------------------------- |
| id               | BIGINT PK | 主键                       |
| category_id      | INT       | 商品类目                   |
| pv_count         | BIGINT    | 浏览数                     |
| fav_count        | BIGINT    | 收藏数                     |
| cart_count       | BIGINT    | 加购数                     |
| buy_count        | BIGINT    | 购买数                     |
| pv_to_buy_rate   | FLOAT     | 浏览到购买转化率           |
| cart_to_buy_rate | FLOAT     | 加购到购买转化率           |
| stat_date        | DATE      | 统计日期                   |

**表 2：`active_trend`（活跃趋势表）**

| 字段         | 类型      | 说明                              |
| ------------ | --------- | --------------------------------- |
| id           | BIGINT PK | 主键                              |
| stat_date    | DATE      | 统计日期                          |
| stat_hour    | INT       | 小时（按天聚合时为 NULL）         |
| pv_count     | BIGINT    | 浏览数                            |
| uv_count     | BIGINT    | 活跃用户数                        |
| total_actions| BIGINT    | 行为总数                          |

**表 3：`recommendation`（ALS 推荐结果表）**

| 字段    | 类型      | 说明               |
| ------- | --------- | ------------------ |
| id      | BIGINT PK | 主键               |
| user_id | INT       | 用户 ID            |
| item_id | INT       | 推荐商品 ID        |
| score   | FLOAT     | 推荐得分           |
| rank_no | INT       | 推荐排名（Top-N）  |

**表 4：`anomaly_user`（异常高频用户表）**

| 字段         | 类型      | 说明                  |
| ------------ | --------- | --------------------- |
| id           | BIGINT PK | 主键                  |
| user_id      | INT       | 用户 ID               |
| action_count | BIGINT    | 当日行为次数          |
| z_score      | FLOAT     | Z-Score 标准化得分    |
| is_anomaly   | TINYINT   | 是否异常（1 是 / 0 否）|
| stat_date    | DATE      | 统计日期              |

**表 5：`chat_session`（对话记录，可选）**

| 字段       | 类型        | 说明           |
| ---------- | ----------- | -------------- |
| id         | BIGINT PK   | 主键           |
| session_id | VARCHAR(64) | 会话 ID        |
| role       | VARCHAR(20) | user/assistant |
| content    | TEXT        | 内容           |
| created_at | DATETIME    | 时间           |

### 3.3 ETL 清洗规则

- 去除 `user_id`、`item_id`、`behavior_type`、`timestamp` 为空或重复的记录
- `behavior_type` 仅保留 `pv`、`fav`、`cart`、`buy` 四类合法行为
- 将秒级 `timestamp` 转换为 datetime，并拆分 `stat_date` 与 `stat_hour`
- 过滤时间范围之外或明显异常的记录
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
│       ├── funnel.py       # 转化漏斗聚合
│       ├── activity_trend.py  # 按小时/天活跃趋势
│       ├── recommend_als.py   # ALS 商品协同过滤推荐
│       └── anomaly.py      # Z-Score 异常高频用户检测
├── agent/
│   ├── graph.py            # LangGraph 编排
│   └── tools.py            # Agent 工具定义
└── db/
    └── models.py           # SQLAlchemy 模型
```

### 4.2 核心接口定义

**GET `/api/dashboard/overview`**  
返回总行为数、活跃用户数、商品数、整体转化率等概览指标。

响应示例：

```json
{
  "total_actions": 100000000,
  "active_users": 1000000,
  "total_items": 4000000,
  "pv_to_buy_rate": 0.021
}
```

**GET `/api/dashboard/behavior-funnel`**  
返回浏览→收藏→加购→购买各环节行为数与转化率，用于漏斗图/柱状图。

**GET `/api/dashboard/activity-trend`**  
返回按小时/天的活跃趋势（PV、UV），用于折线图。

**GET `/api/analysis/anomaly`**  
返回 Z-Score 异常高频用户检测结果。

**GET `/api/analysis/recommend?user_id=1001&top_k=10`**  
返回 ALS 协同过滤为该用户生成的 Top-N 商品推荐。

**POST `/api/chat/query`**  
请求体：

```json
{ "session_id": "abc123", "question": "某类商品加购到购买的转化率是多少？" }
```

响应体：

```json
{
  "answer": "该类目加购到购买转化率为 32.5%。",
  "chart": { "type": "funnel", "data": [...] }
}
```

### 4.3 Spark 转化漏斗聚合任务示例

```python
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("funnel").master("local[*]").getOrCreate()
df = spark.read.csv("data/cleaned/*.csv", header=True, inferSchema=True)

funnel = (df.groupBy("category_id", "behavior_type").count()
            .groupBy("category_id")
            .pivot("behavior_type", ["pv", "fav", "cart", "buy"])
            .sum("count"))

funnel = (funnel.withColumn("pv_to_buy_rate", F.col("buy") / F.col("pv"))
                .withColumn("cart_to_buy_rate", F.col("buy") / F.col("cart")))

funnel.write.jdbc(url=JDBC_URL, table="funnel_summary", mode="overwrite", properties=PROPS)
```

### 4.4 ALS 协同过滤推荐

- 交互矩阵：`user_id` × `item_id`，按行为类型加权（pv=1、fav=2、cart=3、buy=4）构建隐式反馈
- 模型：Spark MLlib `ALS`（交替最小二乘），设置 `rank`、`regParam`、`maxIter`，`coldStartStrategy="drop"`
- 输出：为每个用户生成 Top-N 推荐商品（`score`、`rank_no`），写入 `recommendation` 表

### 4.5 活跃趋势分析

- 按小时聚合：统计每个小时的 PV、UV（`countDistinct user_id`）与行为总数
- 按天聚合：统计每日 PV、UV 与行为总数
- 结果写入 `active_trend` 表，供前端折线图展示

### 4.6 异常检测

按天统计每个用户的行为次数，计算 Z-Score，`|Z| > 3` 标记为异常高频用户，结果写入 `anomaly_user` 表，供前端高亮展示。

---

## 5. AI Agent 设计

### 5.1 编排思路

使用 LangGraph 构建状态图，节点包含：

```
用户提问 → 意图识别 → 工具选择 → 执行查询 → 结果格式化 → 返回
```

### 5.2 工具定义（受限调用，避免自由生成 SQL）

| 工具名              | 功能                              | 参数                  |
| ------------------- | --------------------------------- | --------------------- |
| `query_funnel`      | 按商品类目/日期查转化漏斗及转化率 | category_id, stat_date|
| `query_trend`       | 按小时/天查活跃趋势（PV/UV）      | granularity, stat_date|
| `query_recommend`   | 查用户 Top-N 商品推荐             | user_id, top_k        |
| `query_anomaly_users` | 查异常高频用户                  | threshold, stat_date  |

Agent 只能调用上述工具，不允许自由生成 SQL，保证结果可控、可解释。

### 5.3 对话链路

1. 用户提问（如“某类商品加购到购买的转化率是多少？”） → 2. LLM 解析意图 → 3. 选择工具并提取参数 → 4. 调用后端查询函数 → 5. 将结果交给 LLM 生成自然语言回答 → 6. 若结果含数值序列，附加 `chart` 字段供前端渲染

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

| 页面     | 路由         | 功能                                  |
| -------- | ------------ | ------------------------------------- |
| 数据看板 | `/dashboard` | 概览指标 + 转化漏斗图/柱状图/折线图    |
| AI 对话  | `/chat`      | 自然语言提问 + 图表展示               |
| 异常分析 | `/anomaly`   | 异常高频用户表格高亮                  |

### 6.2 组件划分

```
src/
├── views/
│   ├── Dashboard.vue
│   ├── Chat.vue
│   └── Anomaly.vue
├── components/
│   ├── StatCard.vue        # 指标卡
│   ├── FunnelChart.vue     # 转化漏斗图
│   ├── BarChart.vue        # ECharts 柱状图
│   ├── LineChart.vue       # 活跃趋势折线图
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
    series: [{
      type: 'funnel',
      data: [
        { value: 100000, name: '浏览' },
        { value: 30000, name: '收藏' },
        { value: 20000, name: '加购' },
        { value: 6500, name: '购买' }
      ]
    }]
  })
})
</script>
```

### 6.4 对话交互

- 用户输入 → POST `/api/chat/query` → 渲染回答文本
- 若响应含 `chart`，调用对应图表组件渲染（漏斗图/柱状图/折线图）
- 使用 SSE 可选实现流式回答

---

## 7. 部署与运行

### 7.1 环境要求

- Python 3.10+、Node.js 18+、MySQL 8.0、Java 11（Spark 依赖）
- 内存建议 8GB 以上（local 模式处理千万级行为数据）

### 7.2 启动步骤

```bash
# 1. 数据库初始化
mysql -u root -p < db/init.sql

# 2. 后端依赖
cd backend && pip install -r requirements.txt

# 3. 数据清洗与入库
python etl/clean.py
python spark/jobs/funnel.py
python spark/jobs/activity_trend.py
python spark/jobs/recommend_als.py
python spark/jobs/anomaly.py

# 4. 启动后端
uvicorn main:app --reload --port 8000

# 5. 前端
cd frontend && npm install && npm run dev
```

### 7.3 配置项（`config.py`）

```python
DB_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce"
GLM_API_KEY = "your-api-key"
SPARK_MASTER = "local[*]"
```

---

## 8. 复试讲述要点

### 8.1 项目陈述模板（STAR）

- **背景**：电商行为日志数据量大、字段干净，业务故事线清晰（浏览→收藏→加购→购买），静态报表无法满足灵活分析
- **任务**：负责 Spark 计算层与 Agent 对接
- **方法**：Spark 漏斗聚合 + ALS 协同过滤推荐 + Z-Score 异常检测 + LangGraph 工具调用编排
- **结果**：单机 local 模式处理千万级行为数据，对话式分析自动出图
- **反思**：后续可加 Redis 缓存减少重复计算，引入实时流处理做准实时漏斗

### 8.2 高频追问与回答

| 追问                         | 回答要点                                                    |
| ---------------------------- | ----------------------------------------------------------- |
| 为什么用 Spark 不用 Pandas？ | 千万级行为日志 Pandas 内存吃紧，Spark 分布式聚合与 ALS 更合适 |
| Agent 如何防止胡编？         | LangGraph 限定只能调用预设工具，不自由生成 SQL              |
| ALS 推荐算法原理？           | 矩阵分解 + 交替最小二乘，按行为加权构建隐式反馈，需调 rank/regParam 并处理冷启动 |
| Z-Score 阈值为何取 3？       | 正态分布下 3σ 外概率约 0.3%，兼顾敏感度与误报               |
| 转化漏斗如何定义？           | 浏览→收藏→加购→购买，环节转化率 = 下游行为数 / 上游行为数   |
| 为什么选 LangGraph？         | 状态图编排可追溯每步，比直接调 API 更可控                   |

### 8.3 避坑提醒

- 不要把开源项目整体照搬，需自己跑通 ETL 与 Spark 任务
- 能把一条链路（提问→工具→查询→出图）讲透即可
- 提前准备行为权重、ALS 参数、阈值选择理由等细节

---

## 9. 开发排期建议

| 阶段    | 内容                                          | 建议时长 |
| ------- | --------------------------------------------- | -------- |
| 第 1 周 | 数据下载、ETL 清洗、MySQL 建表                | 3–4 天   |
| 第 2 周 | Spark 漏斗/活跃趋势/ALS 推荐/异常检测          | 4–5 天   |
| 第 3 周 | FastAPI 接口 + LangGraph Agent                | 4–5 天   |
| 第 4 周 | Vue 前端看板与对话页                          | 4–5 天   |
| 第 5 周 | 联调、压测、复试话术准备                      | 3–4 天   |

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
