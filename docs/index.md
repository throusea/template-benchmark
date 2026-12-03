# Benchmark Template

从项目根目录用 Bash 调用命令。方括号表示可选参数，实际执行时省略。

使用前让 Linux 终端能运行 `conda`，然后用 `bash scripts/setup --all` 完成一次初始化。后续命令会自行选择环境。

- [`setup`](commands/setup.md) 准备公共工具、方法和网页手册的环境。
- [`mkdoc`](commands/mkdoc.md) 打开网页手册或构建静态网页。
- [`prepare`](commands/prepare.md) 将原始数据和划分写成训练输入。
- [`train`](commands/train.md) 选择方法和数据，输出运行目录。
- [`evaluate`](commands/evaluate.md) 读取运行并评测指定划分。
- [`compare`](commands/compare.md) 比较同条件的评测结果。
- [`view`](commands/view.md) 打开拟合报告或 TensorBoard 训练曲线。

## 快速开始

```bash
bash scripts/setup --all
bash scripts/prepare --dataset demo --scene linear
bash scripts/train --method linear --dataset demo --scene linear --output runs/demo-linear
bash scripts/evaluate runs/demo-linear
bash scripts/view runs/demo-linear
```

示例数据为 `x` 从 0 到 11、`y=2x+1` 的人工样本。`bash scripts/view runs/demo-linear` 生成 `runs/demo-linear/preview/test.html`，并打印 `VIEW=...`。打开这个文件后，可以对照下面的图。

![线性拟合报告中重合的参考值和预测值，留出样本编号为 4、8、12](assets/quickstart-linear-fit.png)

留出的样本 4、8、12 对应数值 7、15、23。两条线应重合，`runs/demo-linear/holdout/summary.json` 中的 MAE 和 RMSE 应为 0。

用 [compare 的例子](commands/compare.md#示例) 可以比较线性拟合与均值基线。二维曲线和训练参数的比较见[曲线拟合实验](curves.md)。

## 自定义选项

目录、环境和数据记录约定见[自定义选项](extend.md)。网页沿用 [MkDocs 的 Read the Docs 主题](https://www.mkdocs.org/user-guide/choosing-your-theme/#readthedocs)，命令页结构参考 [PowerShell 命令文档](https://learn.microsoft.com/en-us/powershell/module/powershellget/find-command?view=powershellget-2.x)。
