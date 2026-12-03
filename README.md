# Benchmark Template

用统一的目录和命令组织科研实验。下面用自带的 `woven` 曲线跑两组 MLP，从准备数据、训练和评测走到比较报告和 TensorBoard。

## 创建项目

在包含 `template-benchmark/` 的目录运行。目标目录由命令创建，并用 `--name` 设置 README 和网页手册的标题。

```bash
conda run -n base python template-benchmark/tools/new_project.py ../my-benchmark --name "我的 Benchmark"
cd ../my-benchmark
git init
```

## 初始化环境

在能运行 `conda` 的 Linux 终端，从新项目根目录准备本例所需的 MLP 和 TensorBoard 环境。

```bash
bash scripts/setup --method mlp --tensorboard
```

`train --method` 根据方法选环境，评测和拟合报告根据运行记录选环境。数据准备、比较和 TensorBoard 使用公共工具环境。要一次准备全部方法和网页手册环境，可用 `bash scripts/setup --all`。见[初始化手册](docs/commands/setup.md)。

## 复现两组 MLP

从 `data/curves/woven/raw.csv` 读取 201 个样本，每四个点留出一个测试点。两次训练采用相同划分、轮数、学习率和随机种子，只改变网络宽度。

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
bash scripts/prepare --dataset curves --scene woven --test-every 4

RUNS=runs/curves/woven/mlp
for width in 16 64; do
  run="$RUNS/width-$width"
  bash scripts/train --method mlp --dataset curves --scene woven \
    --width "$width" --epochs 603 --learning-rate 0.01 --seed 7 \
    --tensorboard --log-every 20 --output "$run"
  bash scripts/evaluate "$run" --tensorboard
done
```

准备好的划分在 `data/curves/woven/processed/`。每次运行的模型和配置在 `runs/curves/woven/mlp/width-*`。`holdout/` 保存测试集预测和指标，`tensorboard/` 保存训练曲线和最终评测点。再次实验时可以复用已准备的数据，并用 `--output` 为运行和比较选择新目录。

## 比较结果

```bash
bash scripts/compare runs/curves/woven/mlp/width-16 runs/curves/woven/mlp/width-64 \
  --output comparisons/woven-mlp-widths
```

打开 `comparisons/woven-mlp-widths/report.html` 查看拟合轨迹和逐样本误差图。`summary.csv` 保存宽度、指标和相对于第一组的差值，`comparison.json` 记录参与比较的两份评测。省略 `--output` 时，`compare` 会在 `comparisons/` 下自动生成一个目录。

本例在 50 个留出点上得到的参考结果如下。

| MLP 宽度 | MAE | RMSE |
| --- | ---: | ---: |
| 16 | 0.035282 | 0.053182 |
| 64 | 0.025552 | 0.035194 |

## 查看 TensorBoard

```bash
bash scripts/view runs/curves/woven/mlp --backend tensorboard
```

打开终端打印的 `VIEW=` 地址。传入两次运行共同的上级目录，可在同一张图里选择两组 `train/mse` 曲线。`eval/test/mae` 和 `eval/test/rmse` 显示第 603 轮保存的模型在留出集上的评测结果。

想比较不同方法或试另一条曲线，可沿用相同的 [曲线拟合实验](docs/curves.md) 命令。

## 项目目录

```text
third_party/   第三方仓库的检出目录
methods/       方法实现、适配和环境定义
data/          数据集与场景输入
common/        运行时、命令调度和共享逻辑
scripts/       使用者直接调用的命令
runs/          单次运行、配置、日志和检查点
comparisons/   跨运行的比较产物
docs/          命令手册与接入说明
tools/         创建项目和生成示例数据的工具
```

## 网页手册

从项目根目录启动网页手册，首次运行会自动准备文档环境。

```bash
bash scripts/mkdoc
```

默认打开 [命令手册](http://127.0.0.1:18762/)。用 `bash scripts/mkdoc --build` 生成 `.docs-site/` 下的静态网页。端口和其他用法见 [mkdoc 手册](docs/commands/mkdoc.md)。脚本编写约定见 [scripts/README.md](scripts/README.md)，接入自己的数据和方法见[自定义选项](docs/extend.md)。
