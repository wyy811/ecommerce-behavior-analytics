# 数据集下载说明：淘宝用户购物行为数据集（UserBehavior）

本项目的数据源为阿里云天池公开数据集 **淘宝用户购物行为数据集**（User Behavior Data from Taobao for Recommendation）。

## 1. 下载地址

- 天池数据集主页：<https://tianchi.aliyun.com/dataset/649>
- 许可协议：CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享）

页面「数据列表」中提供以下文件：

| 文件 | 大小 | 说明 |
| ---- | ---- | ---- |
| `UserBehavior.csv.zip` | 905.80 MB | 压缩后的原始行为数据 |
| `UserBehavior.csv.zip.md5` | 62 B | 压缩包 MD5 校验文件 |

> 下载需要登录天池账号；页面提示完成学生认证后可免审批下载数据集。
> 本仓库不提交原始数据（已写入 `.gitignore`），需自行下载放置。

## 2. 数据简介

| 项目 | 说明 |
| ---- | ---- |
| 时间范围 | 2017-11-25 ~ 2017-12-03（北京时间） |
| 行为条数 | 100,150,807 |
| 用户数 | 987,994 |
| 商品数 | 4,162,024 |
| 类目数 | 9,439 |
| 文件格式 | CSV，**无表头**，逗号分隔 |
| 编码 | UTF-8 |

字段（按列顺序）：

| 列名 | 说明 |
| ---- | ---- |
| `user_id` | 用户 ID（整数，已脱敏） |
| `item_id` | 商品 ID（整数） |
| `category_id` | 商品类目 ID（整数） |
| `behavior_type` | 行为类型：`pv` 浏览 / `fav` 收藏 / `cart` 加购 / `buy` 购买 |
| `timestamp` | 行为发生时间戳（秒级） |

## 3. 下载与放置步骤

1. 打开 <https://tianchi.aliyun.com/dataset/649> 并登录天池账号。
2. 在「数据列表」中下载 `UserBehavior.csv.zip` 与 `UserBehavior.csv.zip.md5`。
3. 校验压缩包完整性（任选其一）：

   ```bash
   # Windows CMD
   certutil -hashfile UserBehavior.csv.zip MD5

   # Windows PowerShell
   Get-FileHash -Algorithm MD5 .\UserBehavior.csv.zip

   # Git Bash / Linux / macOS
   md5sum UserBehavior.csv.zip
   ```

   将输出结果与 `UserBehavior.csv.zip.md5` 中的值比对。

4. 解压得到 `UserBehavior.csv`（约 3.6 GB），放置到：

   ```
   data/raw/UserBehavior.csv
   ```

5. 运行清洗脚本，输出至 `data/cleaned/`，并在 `data/sample/` 生成小样本：

   ```bash
   conda activate pytorch
   python backend/etl/clean.py
   ```

## 4. 原始数据质量实测（对本地原始文件扫描结果）

| 检查项 | 结果 |
| ------ | ---- |
| 总行数 | 100,150,807 |
| 行为分布 | pv 89,716,264 / cart 5,530,446 / fav 2,888,258 / buy 2,015,839 |
| 异常时间戳 | 55,576 条不在 2017-11-25 00:00 ~ 2017-12-04 00:00（北京时间）内，其中含负值等明显异常（最早 / 最晚可达 1902 年 / 2037 年） |
| 重复记录 | 存在，极少（300 万行块内约 49 条） |
| 空值 / 非法行为 | 未发现异常枚举值 |

清洗脚本 `backend/etl/clean.py` 会按以下规则处理这些脏数据：过滤空值、仅保留四类合法行为、过滤时间范围之外的记录、分块去重，并将 `timestamp` 转为北京时间拆分 `stat_date`（`YYYY-MM-DD`）与 `stat_hour`（0~23）。

清洗后 CSV 列顺序：

```
user_id, item_id, category_id, behavior_type, timestamp, stat_date, stat_hour
```

分块输出为 `data/cleaned/part-*.csv`（每个文件带表头），与 `README.md` 中 Spark 的读取方式 `data/cleaned/*.csv` 保持一致。
