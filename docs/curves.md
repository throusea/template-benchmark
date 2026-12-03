# 曲线拟合实验

## 数据

`data/curves/woven/raw.csv` 和 `data/curves/swirl/raw.csv` 各有 201 个均匀采样点，记录 `t,x,y`。两个坐标都以同一个参数 `t` 为输入，所以轨迹折返或相交时仍能区分对应点。

- **woven** 结合 2 到 8 阶的正弦和余弦项，形成交叉和局部折返。
- **swirl** 让半径和转角随 `t` 改变，再叠加高频扰动，形成半径增长且局部起伏的卷曲轨迹。

可用 `python tools/generate_curves.py --output data/curves-generated --samples 201` 重新生成。两个参数方程都写在生成器里。

## 训练和评测

先初始化模板环境。`train` 会从 `--method` 选择对应的方法环境。用 `SCENE=swirl` 可以复跑另一组数据。

```bash
bash scripts/setup --all
SCENE=woven
RUNS="runs/curves/$SCENE"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1

bash scripts/prepare --dataset curves --scene "$SCENE"
bash scripts/train --method linear --dataset curves --scene "$SCENE" --output "$RUNS/linear/baseline"
bash scripts/train --method poly5 --dataset curves --scene "$SCENE" --output "$RUNS/poly5/baseline"
bash scripts/train --method mlp --dataset curves --scene "$SCENE" --output "$RUNS/mlp/width-16-e2000" \
  --width 16 --epochs 2000 --learning-rate 0.01 --seed 7
bash scripts/train --method mlp --dataset curves --scene "$SCENE" --output "$RUNS/mlp/width-64-e2000" \
  --width 64 --epochs 2000 --learning-rate 0.01 --seed 7
bash scripts/train --method mlp --dataset curves --scene "$SCENE" --output "$RUNS/mlp/width-64-e2000-lr003" \
  --width 64 --epochs 2000 --learning-rate 0.003 --seed 7

for run in linear/baseline poly5/baseline mlp/width-16-e2000 mlp/width-64-e2000 mlp/width-64-e2000-lr003; do
  bash scripts/evaluate "$RUNS/$run"
done
```

默认每四点留出一个测试点，每条曲线用 151 个点训练、50 个点测试。线性和五次多项式用最小二乘。MLP 使用两层 tanh 和 Adam，每次分别拟合两个坐标。坐标 MAE、RMSE 在同一批留出样本上计算。

已按同一划分准备过场景时，可复用 `data/curves/<场景>/processed/`，从训练命令继续。

## 比较方法和超参数

```bash
bash scripts/compare "$RUNS/linear/baseline" "$RUNS/poly5/baseline" "$RUNS/mlp/width-64-e2000" \
  --output "comparisons/$SCENE-methods"
bash scripts/compare "$RUNS/mlp/width-64-e2000" "$RUNS/mlp/width-16-e2000" "$RUNS/mlp/width-64-e2000-lr003" \
  --output "comparisons/$SCENE-mlp-parameters"
```

### 不同方法的拟合轨迹

第一条 `compare` 命令生成 `comparisons/woven-methods/report.html`。下图取自其中的「拟合轨迹」。

![woven 留出集的参考轨迹，以及线性、五次多项式和宽度 64 的 MLP 拟合轨迹](assets/woven-methods-fit.png)

按图例中的方法顺序，线性、五次多项式和 MLP 的 RMSE 约为 `0.730302`、`0.558680` 和 `0.005681`。可在同目录的 `summary.csv` 核对。

### MLP 超参数的逐样本误差

第二条 `compare` 命令生成 `comparisons/woven-mlp-parameters/report.html`。下图取自其中的「逐样本误差」，纵轴是在每个留出点上预测坐标与参考坐标的距离。

![三组 MLP 超参数在 woven 的 50 个留出点上的逐样本误差，横轴为曲线参数 t](assets/woven-mlp-parameters-error.png)

基准为宽度 64、学习率 0.01。改为宽度 16 或将学习率降到 0.003 后，三组的 RMSE 依次约为 `0.005681`、`0.016815` 和 `0.037021`。`summary.csv` 同时记录实际参数和相对于基准的差值。

这个划分测试已知参数区间内的插值。换随机种子、噪声或留出区间时，可以另建运行检查结果的稳定性。
