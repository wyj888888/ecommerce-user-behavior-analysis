# 数据获取说明

本仓库**不包含**原始数据文件（体积超过 GitHub 单文件 100 MB 限制），请按下面步骤自行准备。

## 1. 原始数据集

| 项目 | 内容 |
| --- | --- |
| 名称 | UserBehavior 淘宝用户行为数据集 |
| 来源 | 阿里云天池，数据集 ID **649** |
| 页面 | `https://tianchi.aliyun.com/dataset/649` |
| 规模 | 压缩包 905.8 MB，解压后约 3.5 GB / 1 亿行 |
| 时间范围 | 2017-11-25 ~ 2017-12-03（9 天） |
| 许可 | 阿里巴巴公开数据集，仅用于学习与研究 |

下载后得到 `UserBehavior.csv.zip`，解压出 `UserBehavior.csv`，放到本目录：

```
data/UserBehavior.csv        # 约 3.5 GB，不入库
```

注意：原始 CSV **没有表头**，5 列依次为
`user_id, item_id, category_id, behavior, timestamp`，读取时需指定 `header=None` 与 `names=[...]`。

## 2. 生成抽样数据

```bash
python scripts/01_reservoir_sample.py \
    --input  data/UserBehavior.csv \
    --output data/user_behavior_sample.csv \
    --n 2000000 --seed 42
```

单遍扫描 3.5 GB 文件，约 2~5 分钟，产出 `data/user_behavior_sample.csv`（约 142 MB）。

## 3. 生成清洗数据

```bash
python scripts/02_clean.py \
    --input  data/user_behavior_sample.csv \
    --output data/user_behavior_clean.csv
```

## 4. 只想快速跑通 notebook

`data/user_behavior_sample.csv`（142 MB）已超出 GitHub 限制无法入库。两个轻量替代方案：

**方案 A · 用抽样脚本现造一份小样本**（需要原始数据）

```bash
python scripts/01_reservoir_sample.py --n 100000 --output data/user_behavior_sample.csv
```

**方案 B · 造一份结构一致的模拟数据**（不需要原始数据集，仅用于验证代码能否跑通）

```bash
python scripts/03_make_mock_data.py --rows 200000
```

生成 `data/user_behavior_sample.csv`，列名与真实数据完全一致，notebook 可直接运行；
但指标数值是随机造的，**不能用于报告结论**。

## 5. 已入库的派生数据

`data/sample_metrics.csv` 记录了报告中的全部核心指标（真实数据算出），
即使不下载原始数据，也可以直接查看本项目得出的结论数字。
