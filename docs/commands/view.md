# view

## 语法

```bash
bash scripts/view RUN [--split test|train] [--output DIR]
bash scripts/view RUN_OR_LOG_ROOT --backend tensorboard [--port PORT]
```

## 描述

读取一次运行及其检查点，生成可用浏览器打开的报告。报告显示 MAE、RMSE、参考值和预测值的折线对照，以及逐样本表格。命令打印 HTML 文件路径 `VIEW=...`。

参数曲线的报告在同一张图上绘制参考与预测的二维轨迹，表格展示每个 `t` 对应的两组坐标。

生成拟合报告时，`view` 从 `RUN` 识别方法并使用它的 Conda 环境。TensorBoard 后端使用由 `setup --tensorboard` 准备的公共工具环境。`BENCH_PYTHON` 可优先指定解释器。见 [setup](setup.md)。

选择 TensorBoard 后端时，命令读取一次或多次运行的训练事件文件，启动网页并打印 `VIEW=http://127.0.0.1:端口/`。训练期间和结束后都可查看，在终端按 `Ctrl+C` 关闭网页服务。

用 `evaluate RUN --tensorboard` 写入的评测结果也在同一页面显示。训练曲线位于 `train/`，保存检查点的评测指标位于 `eval/test/` 或 `eval/train/`。

## 示例

```bash
bash scripts/view runs/demo-linear
bash scripts/view runs/demo-linear --split train --output runs/demo-linear/preview-train
```

用浏览器打开第一条输出的 `runs/demo-linear/preview/test.html`，或第二条输出的 `runs/demo-linear/preview-train/train.html`。

也可以查看均值基线。测试集上两条折线的差异更明显。

```bash
bash scripts/view runs/demo-mean
```

执行 [train 的 TensorBoard 示例](train.md#示例) 后，可以打开单次运行，也可以给出两次运行共同的上级目录，在同一张图里叠加训练曲线。

```bash
bash scripts/view runs/curves/woven/mlp/width-16 --backend tensorboard
bash scripts/view runs/curves/woven/mlp --backend tensorboard --port 6006
```

## 参数

- **`RUN`** 使用 `train` 打印的运行目录。
- **`--backend report|tensorboard`** 默认 `report`，生成 HTML 拟合报告。设为 `tensorboard` 后打开训练曲线。
- **`RUN_OR_LOG_ROOT`** TensorBoard 可读取 `RUN/tensorboard/`，也可以从共同的上级目录递归读取多个运行。
- **`--port PORT`** TensorBoard 监听 `127.0.0.1`，默认自动分配空闲端口。
- **`--split test|train`** HTML 报告的数据划分，默认 `test`。
- **`--output DIR`** 指定新的 HTML 报告目录，默认使用 `RUN/preview/`。

## 注释

折线图横轴为样本编号，实线为参考值，虚线为预测值。HTML 文件可以离线打开。重复运行默认命令会刷新相应划分的报告。接入自己的渲染器时，沿用 `view RUN` 和实际输出地址。

TensorBoard 的依赖安装见 [train](train.md#示例)。训练曲线横轴为轮数。若在远程机器运行，可指定 `--port 6006`，在本机执行 `ssh -N -L 6006:127.0.0.1:6006 USER@SERVER`，再打开本机的 `http://127.0.0.1:6006/`。

## 相关链接

- [train](train.md)
- [evaluate](evaluate.md)
- [比较多次运行](compare.md)
- [TensorBoard 的多次运行比较](https://github.com/tensorflow/tensorboard#runs-comparing-different-executions-of-your-model)
