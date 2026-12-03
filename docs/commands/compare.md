# compare

## 语法

```bash
bash scripts/compare RUN_OR_EVAL_A RUN_OR_EVAL_B [更多输入...] [--output DIR]
```

## 描述

汇总两次或更多评测。核对数据集、场景、划分、参考数据和指标协议，再生成 `summary.csv`、`comparison.json` 和浏览器报告 `report.html`。终端打印 `COMPARISON=...`。

## 示例

完成 [train](train.md#示例) 和 [evaluate](evaluate.md#示例) 的两组命令后运行：

```bash
bash scripts/compare runs/demo-linear runs/demo-mean/holdout-custom --output comparisons/demo
```

第一个参数是运行目录，使用其默认的 `holdout/`。第二个是自定义评测目录。打开 `comparisons/demo/report.html` 看拟合图，用 `summary.csv` 读指标，用 `comparison.json` 查两份评测的来源。

打开同目录的 `report.html`，可叠加比较预测、逐样本误差和实际参数。指标差值相对于传入的第一个 RUN。

## 参数

- **`RUN_OR_EVAL_A RUN_OR_EVAL_B`** 至少两个已完成的运行目录或评测目录。
- **`--output DIR`** 指定新的比较目录，默认写到 `comparisons/<比较 ID>/`。

## 注释

比较训练集结果时，直接传入各次 `evaluate --split train` 打印的目录。可以用 `BENCH_COMPARISONS` 更换默认比较目录根。

参数曲线报告按 `t` 连线，拟合轨迹采用等比例坐标轴。逐样本误差图显示预测点与参考点的欧氏距离。用图例复选框可切换要查看的曲线。

## 相关链接

- [evaluate](evaluate.md)
- [view](view.md)
- [曲线拟合实验](../curves.md)
