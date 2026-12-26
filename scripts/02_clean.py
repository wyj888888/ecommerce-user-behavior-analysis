#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据质检与清洗：把抽样数据洗成可分析的干净宽表。

处理三类问题
------------
1. 缺失值 / 重复行：本数据集抽样段无缺失、无重复，但检查动作本身必须保留
   （面试要能回答"你怎么验证数据质量"）。
2. 时间口径：原始 timestamp 为 UTC 秒级时间戳，统一转北京时间（UTC+8）。
3. 脏时间戳：真实埋点数据存在设备时钟错乱、字段错位产生的异常值
   （本项目 200 万行中检出 1,138 行，日期横跨 1920~2025 年），按官方数据
   窗口 2017-11-25 ~ 2017-12-03 过滤剔除。

用法
----
    python scripts/02_clean.py \
        --input data/user_behavior_sample.csv \
        --output data/user_behavior_clean.csv
"""

import argparse
from pathlib import Path

import pandas as pd

COLUMNS = ["user_id", "item_id", "category_id", "behavior", "timestamp"]
VALID_BEHAVIORS = {"pv", "fav", "cart", "buy"}

# 数据集官方声明的行为时间窗口
WINDOW_START = pd.Timestamp("2017-11-25")
WINDOW_END = pd.Timestamp("2017-12-04")  # 右开，覆盖到 12-03 全天


def qc_report(df: pd.DataFrame) -> None:
    """数据体检：缺失、重复、异常值逐项过一遍。"""
    print("=" * 56)
    print("【1】数据体检（清洗前）")
    print(f"规模: {df.shape[0]:,} 行 x {df.shape[1]} 列")
    print(f"缺失值总数: {int(df.isna().sum().sum())}")
    print(f"完全重复行: {int(df.duplicated().sum())}")
    print(f"timestamp 范围: {df['timestamp'].min():,} ~ {df['timestamp'].max():,}")
    print(f"非法行为取值: "
          f"{sorted(set(df['behavior'].unique()) - VALID_BEHAVIORS) or '无'}")


def clean(df: pd.DataFrame):
    """时间转换 + 窗口过滤 + 类型规整。"""
    df = df.copy()

    # 时间戳 -> 北京时间（漏掉这一步，活跃曲线峰值会错位于下午）
    df["time"] = pd.to_datetime(df["timestamp"], unit="s") + pd.Timedelta(hours=8)
    df["date"] = df["time"].dt.date
    df["hour"] = df["time"].dt.hour

    n_before = len(df)
    df = df[(df["time"] >= WINDOW_START) & (df["time"] < WINDOW_END)]
    df = df[df["behavior"].isin(VALID_BEHAVIORS)]

    print("=" * 56)
    print("【2】清洗结果")
    print(f"剔除窗口外脏数据: {n_before - len(df):,} 行 "
          f"(占 {1 - len(df) / n_before:.3%})")
    print(f"清洗后: {len(df):,} 行，覆盖 {df['date'].nunique()} 天")
    return df, n_before - len(df)


def core_metrics(df: pd.DataFrame, stage: str) -> None:
    """核心指标：两套转化率口径 + 行为分布。"""
    pv_cnt = int((df["behavior"] == "pv").sum())
    buy_cnt = int((df["behavior"] == "buy").sum())
    users = df["user_id"].nunique()
    buyers = df.loc[df["behavior"] == "buy", "user_id"].nunique()

    print("=" * 56)
    print(f"【3】核心指标 · {stage}")
    print(f"行数 {len(df):,} / 去重用户 {users:,}")
    print(f"行为分布:\n{df['behavior'].value_counts().to_string()}")
    print(f"事件购买转化率 = 购买次数/点击次数 = "
          f"{buy_cnt:,}/{pv_cnt:,} = {buy_cnt / pv_cnt:.2%}")
    print(f"用户购买转化率 = 购买用户数/总用户数 = "
          f"{buyers:,}/{users:,} = {buyers / users:.2%}")
    print("口径说明: 事件口径分母含重复点击，用户口径已按人去重，"
          "衡量运营效果通常用后者。")


def main():
    ap = argparse.ArgumentParser(description="UserBehavior 数据清洗")
    ap.add_argument("--input", default="data/user_behavior_sample.csv")
    ap.add_argument("--output", default="data/user_behavior_clean.csv")
    ap.add_argument("--no-save", action="store_true", help="只打印报告不写出文件")
    args = ap.parse_args()

    df = pd.read_csv(args.input)
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise SystemExit(f"输入缺少列 {missing}，期望列: {COLUMNS}")

    qc_report(df)
    # 清洗前先算一次：报告中的 1,791,924 / 711,806 / 5.39% 出自这一阶段
    core_metrics(df, "清洗前（200 万行抽样全量）")

    df, dropped = clean(df)
    # 清洗后再算一次：复购率等按天聚合的指标必须基于干净数据
    core_metrics(df, "清洗后（剔除脏时间戳）")

    if not args.no_save:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False)
        print("=" * 56)
        print(f"清洗后数据已写出: {out}")

    print("\n提示: 清洗后的 CSV 体积仍约 140 MB，已加入 .gitignore 不入库；"
          "仓库内 notebook 可直接读取 data/user_behavior_sample.csv 复现全流程。")


if __name__ == "__main__":
    main()
