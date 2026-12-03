# 命令入口

- [setup](../docs/commands/setup.md) 初始化方法、公共工具和文档环境
- [mkdoc](../docs/commands/mkdoc.md) 打开或构建网页手册
- [prepare](../docs/commands/prepare.md) 准备训练数据
- [train](../docs/commands/train.md) 训练并记录一次运行
- [evaluate](../docs/commands/evaluate.md) 评测已有运行
- [compare](../docs/commands/compare.md) 比较同条件评测结果
- [view](../docs/commands/view.md) 查看拟合报告或训练曲线

## 编写入口

1. **可联想。** 命令名对应任务，`--method`、`--dataset`、`--scene` 和 `--output` 表达常用选择。默认值和可选项可从 `--help` 找到。
2. **易用。** 使用同一个入口处理某类任务。方法和数据适配放到各自实现目录。脚本头部注释写清用途和对应代码，关键分支注释说明原因。
3. **高效集成。** `scripts/` 按使用者的操作组织，项目创建和示例数据生成工具放在 `tools/`。共享环境和路径逻辑在 `common/`。
4. **指令之间的关联性。** 打印可以直接交给下一条命令的路径。`RUN` 含运行记录，`evaluate` 和 `view` 可直接读取。`compare` 也接收 `EVALUATION` 指向的自定义评测目录。

参数或输出变更时更新对应命令页的六节内容。新项目接入方法后的目录、记录和环境约定见[自定义选项](../docs/extend.md)。
