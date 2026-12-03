# 自定义选项

## 接入数据

把小型输入放到 `data/<数据集>/<场景>/raw.csv`。已有 `x,y` 或 `t,x,y` 格式的 CSV 可以直接交给 [prepare](commands/prepare.md)。项目外的原始文件用 `--source` 指定，整个数据集存放在其他磁盘时可设置 `BENCH_DATA`。

若需支持新格式，在 `common/experiment.py` 修改 `prepare()`。让它产出训练可读的 `train.csv`、`test.csv` 和 `prepared.json`，并保留实际来源和划分信息。

## 接入方法

在 `methods/<方法>/` 放适配器和依赖声明，在 `common/experiment.py` 的 `METHODS` 中注册模块名。适配器拟合后返回可保存的检查点，再用这个检查点预测。适配器也可以调用方法自己的训练器。各方法在自己的 `environment.yml` 中声明独立的 Conda 环境名，交给 [setup](commands/setup.md) 准备。

用到外部仓库时，把检出放在 `third_party/`，并在方法说明中记录来源、提交和补丁。改动指标定义时，同步更新[评测协议和比较条件](commands/compare.md#注释)。命令用法见[命令手册](index.md)，脚本编写约定见仓库里的 `scripts/README.md`。

## 接入 TensorBoard

把外部训练器的 TensorBoard 日志目录设为 `RUN/tensorboard/`，即可用 [view](commands/view.md) 的 TensorBoard 后端查看。如果训练器需要自行写事件，可以参考 `methods/mlp/model.py` 的训练回调和 `common/tensorboard_support.py` 的事件写入。

## 配置路径

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `BENCH_DATA` | `data/` | 原始和处理后数据的默认根目录 |
| `BENCH_RUNS` | `runs/` | 默认运行结果根目录 |
| `BENCH_COMPARISONS` | `comparisons/` | 默认比较结果根目录 |
| `BENCH_PYTHON` | 根据命令选择公共工具或方法环境 | 指定执行入口的 Python 解释器 |

相对路径从项目根目录解析。生成的运行记录可通过其中的绝对路径找到当时的数据。
