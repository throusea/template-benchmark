# train

## 语法

```bash
bash scripts/train --method METHOD --dataset DATASET --scene SCENE [--output DIR] [--tensorboard]
bash scripts/train --method METHOD --data-dir DIR [--output DIR] [--tensorboard]
bash scripts/train --method mlp --data-dir DIR \
  [--width N] [--epochs N] [--learning-rate RATE] [--seed N] [--output DIR] \
  [--tensorboard [--log-every N]]
```

## 描述

用准备好的训练集拟合方法。一次训练生成一个独立的运行目录，包含 `run.json`、`model.json` 和 `train.log`。终端打印 `RUN=...`，该路径可交给评测和查看。

`--method` 同时选择方法和该方法的 Conda 环境。命令在子进程里使用该环境。添加方法后，可用 `bash scripts/setup --method METHOD` 补齐它的环境。自备解释器可用 `BENCH_PYTHON` 指定。见 [setup](setup.md)。

启用 `--tensorboard` 后，训练开始时打印 `TRAINING_RUN` 和 `TENSORBOARD_LOGDIR`，并写入 `RUN/tensorboard/events.out.tfevents.*`。训练期间可以用另一个终端打开 TensorBoard。模型写完后才发布 `run.json` 和 `RUN`。

## 示例

```bash
bash scripts/train --method linear --dataset demo --scene linear --output runs/demo-linear
bash scripts/train --method mean --data-dir data/demo/linear/processed --output runs/demo-mean
```

先运行 [prepare](prepare.md#示例) 的第一个命令。两个例子分别拟合线性模型和常数均值。

下面用 `woven` 曲线比较两种 MLP 宽度。先用 `setup` 准备训练和查看所需的依赖。

```bash
bash scripts/setup --method mlp --tensorboard
bash scripts/prepare --dataset curves --scene woven --test-every 4
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
RUNS=runs/curves/woven/mlp
for width in 16 64; do
  run="$RUNS/width-$width"
  bash scripts/train --method mlp --dataset curves --scene woven \
    --width "$width" --epochs 603 --learning-rate 0.01 --seed 7 \
    --tensorboard --log-every 20 --output "$run"
  bash scripts/evaluate "$run" --tensorboard
done
bash scripts/view "$RUNS" --backend tensorboard
```

## 参数

- **`--method METHOD`** 支持 `linear`、`mean`、五次多项式 `poly5` 和 `mlp`。
- **`--dataset DATASET`** 和 **`--scene SCENE`** 共同选中默认准备目录。
- **`--data-dir DIR`** 直接传入 `DATA` 打印的目录，可代替数据集和实例参数。
- **`--output DIR`** 指定新运行目录。默认写到 `runs/DATASET/SCENE/METHOD/<运行 ID>/`。
- **`--width N`** MLP 每层的隐藏单元数，默认 32。
- **`--epochs N`** MLP 的完整训练轮数，默认 2000。
- **`--learning-rate RATE`** MLP 的 Adam 学习率，默认 0.01。
- **`--seed N`** MLP 的随机种子，默认 7。
- **`--tensorboard`** 将事件写到 `RUN/tensorboard/`。用 `--output` 选择运行目录，日志随运行目录移动。
- **`--log-every N`** MLP 日志采样间隔，开启 TensorBoard 后默认 25 轮。始终记录第一轮和最后一轮。

## 注释

运行记录冻结方法、输入路径、划分哈希和方法源码哈希。可以用 `BENCH_RUNS` 更换默认运行根。方法相关参数由各项目按需要扩展。

参数曲线以 `t` 为输入，分别拟合 `x(t)` 和 `y(t)`。五次多项式和 MLP 使用 NumPy，各自的 Conda 环境定义在方法目录。

`train/mse` 衡量训练集在原始目标尺度上的均方误差。对参数曲线，它是 `train/mse_x` 和 `train/mse_y` 在相同轮数的平均值。两轴依次训练，平均值从第二轴开始训练后出现。一次性求解的方法仅记录一个拟合后数据点。

## 相关链接

- [setup](setup.md)
- [prepare](prepare.md)
- [evaluate](evaluate.md)
- [view](view.md)
- [曲线拟合实验](../curves.md)
