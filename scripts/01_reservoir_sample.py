#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
从原始 UserBehavior.csv（约 1 亿行 / 3.5 GB）中等概率随机抽样。

为什么需要这一步
----------------
原始文件按 user_id 排序。若直接用 pd.read_csv(..., nrows=1_000_000) 取前 100 万行，
等价于只取"排序靠前的一小撮重度用户"（9,739 人产生 100 万条行为），
算出的用户购买转化率会虚高到 68.68%，严重偏离电商 2%~5% 的常识区间。

蓄水池抽样（Reservoir Sampling）保证每一行被抽中的概率严格相等（N / 总行数），
与它在文件中的位置无关，从而消除样本偏差。

用法
----
    python scripts/01_reservoir_sample.py \
        --input data/UserBehavior.csv \
        --output data/user_behavior_sample.csv \
        --n 2000000 --seed 42

单遍顺序扫描，内存只驻留 N 行文本，实测 3.5 GB 文件约 2~5 分钟。
"""

import argparse
import io
import random
from pathlib import Path

COLUMNS = ["user_id", "item_id", "category_id", "behavior", "timestamp"]


def sample(input_path: Path, n: int, seed: int):
    """标准蓄水池抽样：只读一遍文件，不整体加载到内存。"""
    rng = random.Random(seed)
    reservoir = []

    with input_path.open("r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i < n:
                reservoir.append(line)
            else:
                j = rng.randint(0, i)  # 以 n/(i+1) 的概率替换
                if j < n:
                    reservoir[j] = line

    return reservoir, i + 1


def main():
    ap = argparse.ArgumentParser(description="UserBehavior 蓄水池随机抽样")
    ap.add_argument("--input", default="data/UserBehavior.csv", help="原始 CSV 路径")
    ap.add_argument("--output", default="data/user_behavior_sample.csv", help="抽样结果路径")
    ap.add_argument("--n", type=int, default=2_000_000, help="抽样行数（默认 200 万）")
    ap.add_argument("--seed", type=int, default=42, help="随机种子，固定后结果可复现")
    args = ap.parse_args()

    import pandas as pd  # 延迟导入，方便只看逻辑时不依赖 pandas

    input_path = Path(args.input)
    if not input_path.exists():
        raise SystemExit(
            f"未找到原始数据 {input_path}\n"
            "请先从天池下载 UserBehavior 数据集（见 data/README.md），"
            "或跳过本步骤直接使用仓库说明中的抽样结果。"
        )

    print(f"扫描 {input_path} ，目标抽样 {args.n:,} 行（seed={args.seed}）...")
    reservoir, total = sample(input_path, args.n, args.seed)
    print(f"原始总行数: {total:,}  实际抽样: {len(reservoir):,}  "
          f"抽样比例: {len(reservoir) / total:.2%}")

    df = pd.read_csv(
        io.StringIO("".join(reservoir)),
        header=None,            # 原始文件无表头
        names=COLUMNS,
    )

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"已写出: {output_path}  shape={df.shape}")

    # 抽样质量自检：若 user_id 覆盖范围明显偏小，说明抽样仍有位置偏差
    print("\n[自检] user_id 范围: "
          f"{df['user_id'].min():,} ~ {df['user_id'].max():,}，"
          f"去重用户数: {df['user_id'].nunique():,}")
    print("[自检] 行为分布:")
    print(df["behavior"].value_counts().to_string())


if __name__ == "__main__":
    main()
