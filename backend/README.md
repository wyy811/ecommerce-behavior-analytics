# backend — 后端服务

基于 Python 3.10 + FastAPI + SQLAlchemy 的后端服务，承载数据接口、分析接口与 Agent 对话接口，并包含 ETL、Spark 计算与 LangGraph Agent 模块。

## 目录结构（规划）

```
backend/
├── main.py                 # FastAPI 入口
├── config.py               # 配置（DB_URL、GLM_API_KEY、SPARK_MASTER）
├── requirements.txt        # 后端依赖清单
├── api/
│   └── routers/            # 路由：dashboard / analysis / chat
├── db/
│   └── models.py           # SQLAlchemy 模型
├── etl/
│   └── clean.py            # 数据清洗
├── spark/
│   └── jobs/               # 漏斗聚合、活跃趋势、ALS 推荐、异常检测
└── agent/
    ├── graph.py            # LangGraph 编排
    └── tools.py            # Agent 工具定义
```

## 模块职责

| 模块 | 职责 |
| ---- | ---- |
| api | 对外提供 REST / SSE 接口 |
| db | 数据库连接与 ORM 模型（funnel_summary、active_trend、recommendation、anomaly_user、chat_session） |
| etl | 电商用户行为日志清洗、校验、入库 |
| spark | PySpark local 模式转化漏斗、活跃趋势、ALS 推荐与 Z-Score 异常检测 |
| agent | 自然语言 → 意图识别 → 工具调用 → 结果格式化 |

## 启动步骤

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## 依赖（规划）

`fastapi`、`uvicorn`、`sqlalchemy`、`pymysql`、`pyspark`、`langgraph`、`langchain-openai`、`pandas`

## 配置项（config.py）

```python
DB_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce"
GLM_API_KEY = "your-api-key"
SPARK_MASTER = "local[*]"
```
