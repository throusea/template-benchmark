"""View a fitted run or serve a directory of TensorBoard logs."""

from common.experiment import predict_run
from common.report import fit_chart, write_report
from common.runtime import project_path, reserve
from common.tensorboard_support import serve


def view(run, split=None, output=None, backend="report", port=None):
    if backend == "tensorboard":
        if split is not None or output is not None:
            raise ValueError("--split and --output apply to the report backend.")
        return serve(run, port)
    if port is not None:
        raise ValueError("--port requires --backend tensorboard.")
    split = split or "test"
    run = project_path(run)
    record, samples, metrics = predict_run(run, split)
    if output is None:
        output = run / "preview"
        output.mkdir(exist_ok=True)
    else:
        output = project_path(output)
        reserve(output)

    task = record.get("task", "scalar")
    if task == "curve":
        columns = ("样本", "t", "参考 x", "参考 y", "预测 x", "预测 y")
        keys = ("t", "x", "y", "prediction_x", "prediction_y")
    else:
        columns = ("样本", "输入", "参考值", "预测值")
        keys = ("x", "target", "prediction")
    rows = [(row["sample_id"], *(f"{row[key]:.6g}" for key in keys)) for row in samples]
    report = output / f"{split}.html"
    write_report(report, f"{record['dataset']} / {record['scene']} / {record['method']}",
                 f"划分 {split} · {metrics['count']} 个样本 · MAE {metrics['mae']:.4f} · RMSE {metrics['rmse']:.4f}",
                 [fit_chart(task, samples, [("预测值", samples)])], "逐样本数据", columns, rows)
    return report
