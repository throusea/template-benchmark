# prepare

## 语法

```bash
bash scripts/prepare --dataset DATASET --scene SCENE \
  [--source FILE] [--test-every N] [--output DIR]
```

## 描述

把原始输入转换成可训练数据。支持标量数据 `x,y` 和参数曲线 `t,x,y`。每第 N 条记录留到测试集，其余用于训练。输出 `train.csv`、`test.csv` 和 `prepared.json`，并打印 `DATA=...`。

## 示例

```bash
bash scripts/prepare --dataset demo --scene linear
bash scripts/prepare --dataset demo --scene alternate \
  --source data/demo/linear/raw.csv --test-every 3 --output data/demo/linear-every3/processed
```

第一条输出 `data/demo/linear/processed/`。第二条重用同一个原始文件，另写一份划分到 `data/demo/linear-every3/processed/`。

## 参数

- **`--dataset DATASET`** 数据集名称。
- **`--scene SCENE`** 实验实例名称。必须与数据集一起指定。
- **`--source FILE`** 原始 CSV，表头为 `x,y` 或 `t,x,y`。默认读 `data/DATASET/SCENE/raw.csv`。
- **`--test-every N`** 每第 N 条样本留作测试，默认 4。
- **`--output DIR`** 写入新的输出目录。默认 `data/DATASET/SCENE/processed/`。

## 注释

`prepared.json` 记录原始文件来源、划分参数和哈希。已有准备结果可直接复用。可用 `BENCH_DATA` 更换默认数据根。

## 相关链接

- [train](train.md)
- [曲线拟合实验](../curves.md)
- [接入数据](../extend.md#接入数据)
