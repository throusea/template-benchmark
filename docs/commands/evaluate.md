# evaluate

## 语法

```bash
bash scripts/evaluate RUN [--split test|train] [--output DIR] [--tensorboard]
```

## 描述

恢复检查点，计算示例方法在指定数据划分的 MAE 和 RMSE。输出 `predictions.csv`、`summary.json` 和 `evaluation.json`，打印 `EVALUATION=...`。

启用 `--tensorboard` 后，指标也写到 `RUN/tensorboard/`。如果输出目录里已有匹配这次运行和划分的评测，直接用 `summary.json` 补写曲线点。

`evaluate` 在运行记录指定的方法环境里计算指标，并在公共工具环境里将已保存的指标导出到 TensorBoard。可用 `BENCH_PYTHON` 优先指定解释器。见 [setup](setup.md)。

## 示例

```bash
bash scripts/evaluate runs/demo-linear
bash scripts/evaluate runs/demo-mean --output runs/demo-mean/holdout-custom
```

第一条写到 `runs/demo-linear/holdout/`，第二条写到 `runs/demo-mean/holdout-custom/`。两份结果都可以交给 [compare](compare.md)。

下面给线性示例的留出集评测补写 TensorBoard 日志。`view` 读取同一个 RUN。

```bash
bash scripts/setup --method linear --tensorboard
bash scripts/evaluate runs/demo-linear --tensorboard
bash scripts/view runs/demo-linear --backend tensorboard
```

## 参数

- **`RUN`** 使用 `train` 打印的运行目录。
- **`--split test|train`** 评测划分，默认 `test`。
- **`--output DIR`** 指定新评测目录。测试集默认 `RUN/holdout/`，训练集默认 `RUN/evaluation-train/`。
- **`--tensorboard`** 将保存或刚算出的 MAE、RMSE 写到 `RUN/tensorboard/`，并打印 `TENSORBOARD_LOGDIR=...`。与 `--output` 一起用时，从指定评测目录读取结果。

## 注释

`evaluation.json` 记录原运行、评测划分、参考数据哈希和指标协议。自定义输出目录仍保留这些信息。重新评测时可指定新目录。

参数曲线的 MAE 和 RMSE 对留出点的两个坐标误差一起聚合。`predictions.csv` 保存 `t`、参考坐标和预测坐标。

TensorBoard 中的 `eval/test/mae` 和 `eval/test/rmse` 各记录一个点。使用 `--split train` 时，指标记在 `eval/train/` 下。横轴是保存检查点时的训练轮数，一次性拟合的方法使用第 1 步。重复补写同一份评测时，沿用该划分的事件文件。

## 相关链接

- [train](train.md)
- [compare](compare.md)
- [view](view.md)
- [曲线拟合实验](../curves.md)
