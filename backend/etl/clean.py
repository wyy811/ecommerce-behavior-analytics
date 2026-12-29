"""电商用户行为数据（天池 UserBehavior）清洗脚本。

原始文件 data/raw/UserBehavior.csv 约 1 亿行 / 3.6GB，无表头，列顺序为：
    user_id, item_id, category_id, behavior_type, timestamp(秒级)

清洗规则（见 README.md 3.3 与 backend/etl/README.md）：
    1. 去除必需字段为空 / 非法数值的记录
    2. behavior_type 仅保留 pv、fav、cart、buy
    3. timestamp 过滤到数据集时间范围 2017-11-25 ~ 2017-12-03（北京时间）
    4. 去除重复记录（按块内去重，跨块重复极少，可通过全量 drop_duplicates 进一步处理）
    5. 将秒级 timestamp 转为北京时间 datetime，并拆分 stat_date、stat_hour
    6. 输出清洗后 CSV（带表头）至 data/cleaned/，并生成小样本至 data/sample/

运行（conda pytorch 环境）：
    conda activate pytorch
    python backend/etl/clean.py
    python backend/etl/clean.py --sample-size 50000   # 自定义样本量
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "data" / "raw" / "UserBehavior.csv"
DEFAULT_OUTPUT_DIR = ROOT / "data" / "cleaned"
DEFAULT_SAMPLE_PATH = ROOT / "data" / "sample" / "sample.csv"

RAW_COLUMNS = ["user_id", "item_id", "category_id", "behavior_type", "timestamp"]
VALID_BEHAVIORS = {"pv", "fav", "cart", "buy"}
OUTPUT_COLUMNS = RAW_COLUMNS + ["stat_date", "stat_hour"]

# 数据集覆盖 2017-11-25 00:00:00 ~ 2017-12-03 23:59:59（北京时间）
TIMEZONE = "Asia/Shanghai"
START_TS = int(pd.Timestamp("2017-11-25 00:00:00", tz=TIMEZONE).timestamp())
END_TS = int(pd.Timestamp("2017-12-04 00:00:00", tz=TIMEZONE).timestamp())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="清洗淘宝用户行为数据集 UserBehavior.csv")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="原始 CSV 路径")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR, help="清洗结果输出目录")
    parser.add_argument("--sample-path", type=Path, default=DEFAULT_SAMPLE_PATH, help="小样本输出路径")
    parser.add_argument("--chunk-size", type=int, default=3_000_000, help="分块读取行数")
    parser.add_argument("--sample-size", type=int, default=100_000, help="样本数据行数，0 表示不生成")
    return parser.parse_args()


def clean_chunk(df: pd.DataFrame, stats: dict[str, int]) -> pd.DataFrame:
    """对单个数据块执行清洗、过滤与字段拆分。"""
    stats["total_rows"] += len(df)

    # 1. 数值列强制转换，无法解析的值变为 NaN 后统一丢弃
    for col in ("user_id", "item_id", "category_id", "timestamp"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    before = len(df)
    df = df.dropna(subset=RAW_COLUMNS)
    stats["dropped_null"] += before - len(df)
    if df.empty:
        return df

    # 2. 行为类型规范化并只保留四类合法行为
    df["behavior_type"] = df["behavior_type"].astype(str).str.strip().str.lower()
    before = len(df)
    df = df[df["behavior_type"].isin(VALID_BEHAVIORS)]
    stats["dropped_invalid_behavior"] += before - len(df)
    if df.empty:
        return df

    # 3. 过滤时间范围之外的异常记录
    before = len(df)
    in_range = (df["timestamp"] >= START_TS) & (df["timestamp"] < END_TS)
    df = df[in_range]
    stats["dropped_out_of_range"] += before - len(df)
    if df.empty:
        return df

    # 4. 去重（块内）
    before = len(df)
    df = df.drop_duplicates()
    stats["dropped_duplicate"] += before - len(df)
    if df.empty:
        return df

    # 5. 秒级时间戳 -> 北京时间，拆分日期与小时
    for col in ("user_id", "item_id", "category_id", "timestamp"):
        df[col] = df[col].astype("int64")
    dt = pd.to_datetime(df["timestamp"], unit="s", utc=True).dt.tz_convert(TIMEZONE)
    df["stat_date"] = dt.dt.strftime("%Y-%m-%d")
    df["stat_hour"] = dt.dt.hour.astype("int8")

    df = df[OUTPUT_COLUMNS]
    stats["cleaned_rows"] += len(df)
    for behavior, count in df["behavior_type"].value_counts().items():
        stats[f"behavior_{behavior}"] = stats.get(f"behavior_{behavior}", 0) + int(count)
    return df


def main() -> None:
    args = parse_args()

    if not args.input.exists():
        raise SystemExit(
            f"未找到原始数据：{args.input}\n"
            "请先按 docs/dataset-download.md 从天池下载并解压到 data/raw/。"
        )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    # 清理上一次的分块输出，避免 Spark 读取时混入旧文件
    for old_file in args.output_dir.glob("part-*.csv"):
        old_file.unlink()

    stats: dict[str, int] = {
        "total_rows": 0,
        "dropped_null": 0,
        "dropped_invalid_behavior": 0,
        "dropped_out_of_range": 0,
        "dropped_duplicate": 0,
        "cleaned_rows": 0,
    }

    sample_parts: list[pd.DataFrame] = []
    sample_collected = 0
    start = time.time()
    part_no = 0
    reader = pd.read_csv(
        args.input,
        header=None,
        names=RAW_COLUMNS,
        chunksize=args.chunk_size,
        low_memory=False,
    )

    for part_no, chunk in enumerate(reader, start=1):
        cleaned = clean_chunk(chunk, stats)
        if cleaned.empty:
            continue

        out_file = args.output_dir / f"part-{part_no:05d}.csv"
        cleaned.to_csv(out_file, index=False)

        if args.sample_size > 0 and sample_collected < args.sample_size:
            need = args.sample_size - sample_collected
            sample_parts.append(cleaned.head(need))
            sample_collected += min(need, len(cleaned))

        print(
            f"[part {part_no:03d}] 已读取 {stats['total_rows']:,} 行，"
            f"累计清洗 {stats['cleaned_rows']:,} 行，耗时 {time.time() - start:.1f}s",
            flush=True,
        )

    # 生成小样本，便于本地调试与前端联调
    if args.sample_size > 0 and sample_parts:
        args.sample_path.parent.mkdir(parents=True, exist_ok=True)
        pd.concat(sample_parts, ignore_index=True).to_csv(args.sample_path, index=False)

    dropped = (
        stats["dropped_null"]
        + stats["dropped_invalid_behavior"]
        + stats["dropped_out_of_range"]
        + stats["dropped_duplicate"]
    )
    print("\n========== 清洗完成 ==========")
    print(f"原始记录数：{stats['total_rows']:,}")
    print(f"  空值/非法数值：{stats['dropped_null']:,}")
    print(f"  非法行为类型：{stats['dropped_invalid_behavior']:,}")
    print(f"  时间越界/异常：{stats['dropped_out_of_range']:,}")
    print(f"  重复记录：{stats['dropped_duplicate']:,}")
    print(f"丢弃合计：{dropped:,}")
    print(f"清洗后记录数：{stats['cleaned_rows']:,}")
    for behavior in ("pv", "fav", "cart", "buy"):
        print(f"  {behavior}: {stats.get(f'behavior_{behavior}', 0):,}")
    print(f"输出目录：{args.output_dir}（{part_no} 个分块文件）")
    if args.sample_size > 0:
        print(f"样本文件：{args.sample_path}（{sample_collected:,} 行）")
    print(f"总耗时：{time.time() - start:.1f}s")


if __name__ == "__main__":
    main()
