# setup

## 语法

```bash
bash scripts/setup [--method METHOD | --all] [--tensorboard] [--update]
bash scripts/setup --docs [--update]
source scripts/setup [--method METHOD | --all] [--tensorboard] [--update]
source scripts/setup --docs [--update]
```

## 描述

按选项创建或复用公共工具环境、方法环境和网页手册环境。声明文件分别位于 `common/environment.yml`、`methods/METHOD/environment.yml` 和 `common/docs-environment.yml`。每个准备好的环境都会打印一行 `CONDA_ENV=...`。

## 示例

在能运行 `conda` 的 Linux 终端进入项目根目录。WSL 使用安装在 WSL 内的 Conda。

```bash
# 一次准备方法、公共工具和网页手册的环境
bash scripts/setup --all
bash scripts/prepare --dataset demo --scene linear
bash scripts/train --method linear --dataset demo --scene linear

# 准备 MLP 和网页查看器所需的 TensorBoard 依赖
bash scripts/setup --method mlp --tensorboard
```

训练示例读取 `data/demo/linear/processed/`。修改方法依赖后，可用 `bash scripts/setup --method mlp --update` 应用当前定义。

## 参数

- **`--method METHOD`** 选中 `methods/` 下对应目录，默认 `linear`。
- **`--all`** 准备公共工具、网页手册和 `methods/` 下所有提供 `environment.yml` 的方法环境。
- **`--docs`** 准备网页手册环境。运行 `mkdoc` 时会自动执行这一步。
- **`--tensorboard`** 为所选方法和公共工具安装 `requirements-tensorboard.txt`，分别用于记录和查看曲线。
- **`--update`** 用环境声明更新所选的已有环境。首次创建也可以使用。

## 注释

用 `conda env list` 查看环境路径。环境由 Conda 写入它配置的环境目录，使用 `CONDA_ENVS_PATH` 可指定该位置。新项目若希望有独立的环境名称，在首次运行前修改 `environment.yml` 的 `name`。

`--all`、`--method` 和 `--docs` 分别对应批量、指定方法和网页手册，可任选一种。批量准备后直接执行 `train --method`、`evaluate RUN` 和 `view RUN`。调试时，可用 `source scripts/setup --method METHOD` 进入单个方法环境，或用 `BENCH_PYTHON` 指定解释器。

## 相关链接

- [train](train.md)
- [view](view.md)
- [mkdoc](mkdoc.md)
- [自定义选项](../extend.md)
