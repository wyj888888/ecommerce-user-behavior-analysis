#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
生成一份与真实数据结构完全一致的模拟样本，用于快速验证 notebook 能否跑通。

适用场景
--------
原始 UserBehavior 数据集 3.5 GB 且需天池登录下载。若只想确认代码链路可运行，
用本脚本秒级生成一份同结构数据即可。

重要提醒
--------
本脚本产出的是**随机造的数据**，各项指标没有业务含义，
仅用于验证代码可运行性，绝不能替代真实数据得出的报告结论。

用法
----
    python scripts/03_make_mock_data.py --rows 200000
    python scripts/03_make_mock_data.py --rows 200000 --output data/user_behavior_sample.csv
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# 2017-11-25 00:00:00 UTC ~ 2017-12-03 23:59:59 UTC（数据集官方窗口）
T_START = 1_511_539_200
T_END = 1_512_316_799


def make(rows: int, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    n_users = max(int(rows / 3), 1)
    user_id = rng.integers(1, 1_018_012, size=rows)
    item_id = rng.integers(100_000, 5_000_000, size=rows)
    category_id = rng.integers(1_000_000, 5_000_000, size=rows)

    # 行为概率参照真实分布: pv ~89.6%, cart ~5.5%, fav ~2.9%, buy ~2.0%
    behavior = rng.choice(
        ["pv", "cart", "fav", "buy"],
        size=rows,
        p=[0.896, 0.055, 0.029, 0.020],
    )
    timestamp = rng.integers(T_START, T_END, size=rows)

    df = pd.DataFrame(
        {
            "user_id": user_id,
            "item_id": item_id,
            "category_id": category_id,
            "behavior": behavior,
            "timestamp": timestamp,
        }
    )

    # 掺入 0.06% 异常时间戳，用于演练脏数据排查（与真实数据集比例一致）
    n_dirty = max(int(rows * 0.0006), 1)
    dirty_idx = rng.choice(df.index, size=n_dirty, replace=False)
    df.loc[dirty_idx, "timestamp"] = rng.choice(
        [-155_348_139, 176_098_504, -864_000_000], size=n_dirty
    )

    print(f"[mock] 生成 {rows:,} 行，其中故意掺入 {n_dirty} 行异常时间戳")
    print(f"[mock] 去重用户数: {df['user_id'].nunique():,}（真实样本为 711,806）")
    return df


def main():
    ap = argparse.ArgumentParser(description="生成模拟样本数据")
    ap.add_argument("--rows", type=int, default=200_000, help="生成行数，默认 20 万")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--output", default="data/user_behavior_sample.csv")
    args = ap.parse_args()

    df = make(args.rows, args.seed)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"[mock] 已写出 {out}  shape={df.shape}")
    print("[mock] 注意: 这是随机数据，指标无业务含义，仅用于验证代码可运行。")


if __name__ == "__main__":
    main()
