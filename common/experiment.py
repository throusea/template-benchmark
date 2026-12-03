"""The sample experiment. Replace its data and metric logic for a new benchmark."""

import csv
from functools import partial
from importlib import import_module
import json
from math import isfinite, sqrt
from pathlib import Path
from statistics import mean

from common.report import error_chart, fit_chart, write_report
from common.runtime import (
    evaluation_directory, identifier, project_path, read_record, recorded_path, reserve, run_id, sha256, storage, write_record,
)
from common.tensorboard_support import DEFAULT_LOG_EVERY, LOG_DIRECTORY, TrainingMetrics, write_evaluation


# Resolve only the chosen adapter after the command selects its environment.
METHODS = {
    "linear": "methods.linear.model",
    "mean": "methods.mean.model",
    "poly5": "methods.poly5.model",
    "mlp": "methods.mlp.model",
}
SPLITS = ("train", "test")
PROTOCOLS = {"scalar": "regression-mae-rmse-v1", "curve": "parametric-xy-mae-rmse-v1"}
SAMPLE_COLUMNS = {"scalar": ("sample_id", "x", "target"), "curve": ("sample_id", "t", "x", "y")}
PREDICTION_COLUMNS = {"scalar": ("prediction",), "curve": ("prediction_x", "prediction_y")}


def scene_directory(dataset, scene):
    return storage("BENCH_DATA", "data") / identifier(dataset) / identifier(scene)


def write_csv(path, columns, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, columns)
        writer.writeheader()
        writer.writerows(rows)


def prepare(dataset, scene, source, test_every, output):
    folder = scene_directory(dataset, scene)
    source = project_path(source) if source else folder / "raw.csv"
    output = project_path(output) if output else folder / "processed"
    if test_every < 2:
        raise ValueError("--test-every must be at least 2")

    rows = {split: [] for split in SPLITS}
    input_hash = sha256(source)
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames == ["x", "y"]:
            task, targets = "scalar", ("x", "target")
        elif reader.fieldnames == ["t", "x", "y"]:
            task, targets = "curve", ("t", "x", "y")
        else:
            raise ValueError("Expected CSV header x,y or t,x,y")
        for index, row in enumerate(reader, start=1):
            values = [float(row[key]) for key in reader.fieldnames]
            if not all(map(isfinite, values)):
                raise ValueError(f"Non-finite sample at row {index}")
            split = "test" if index % test_every == 0 else "train"
            rows[split].append({"sample_id": index, **dict(zip(targets, values))})
    if not all(rows.values()):
        raise ValueError("Both splits need at least one row. Adjust --test-every or add data.")
    if sha256(source) != input_hash:
        raise ValueError(f"Input changed during preparation: {source}")

    reserve(output)
    splits = {}
    for split, samples in rows.items():
        path = output / f"{split}.csv"
        write_csv(path, SAMPLE_COLUMNS[task], samples)
        splits[split] = {"sha256": sha256(path), "count": len(samples)}
    write_record(output, "prepared.json", {
        "dataset": dataset, "scene": scene, "task": task, "source": str(source),
        "source_sha256": input_hash, "test_every": test_every, "splits": splits,
    })
    return output


def read_numeric_csv(path, columns):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != columns:
            raise ValueError(f"Unexpected columns in {path}; expected {', '.join(columns)}")
        return [{"sample_id": int(row["sample_id"]), **{key: float(row[key]) for key in columns[1:]}}
                for row in reader]


def read_samples(directory, split, expected_hash, task):
    path = directory / f"{split}.csv"
    if sha256(path) != expected_hash:
        raise ValueError(f"Prepared split changed: {path}")
    return read_numeric_csv(path, SAMPLE_COLUMNS[task])


def fit_model(method, selected, training, task, parameters, metrics=None, log_every=None):
    def fit(samples, axis=None):
        if metrics is None:
            return selected.fit(samples, **parameters)
        if method == "mlp":
            return selected.fit(samples, **parameters, on_epoch=partial(metrics.record, axis), log_every=log_every)
        checkpoint = selected.fit(samples, **parameters)
        mse = mean((selected.predict(checkpoint, row["x"]) - row["target"]) ** 2 for row in samples)
        metrics.record(axis, 1, mse)
        return checkpoint

    if task == "curve":
        # Fit each coordinate against t, including for self-crossing curves.
        return {"coordinates": {
            axis: fit([{"x": row["t"], "target": row[axis]} for row in training], axis) for axis in ("x", "y")
        }}
    return fit(training)


def train(method, dataset, scene, data_dir, output, *, width=None, epochs=None, learning_rate=None, seed=None,
          tensorboard=False, log_every=None):
    if log_every is not None and (not tensorboard or method != "mlp" or log_every < 1):
        raise ValueError("--log-every requires --method mlp, --tensorboard, and a positive epoch interval.")
    if data_dir is not None:
        if dataset is not None or scene is not None:
            raise ValueError("Choose --data-dir or --dataset and --scene.")
        directory = project_path(data_dir)
    else:
        if dataset is None or scene is None:
            raise ValueError("Pass both --dataset and --scene, or pass --data-dir.")
        directory = scene_directory(dataset, scene) / "processed"
    prepared = read_record(directory, "prepared.json")
    task = prepared.get("task", "scalar")
    selected = import_module(METHODS[method])
    supplied = {key: value for key, value in {
        "width": width, "epochs": epochs, "learning_rate": learning_rate, "seed": seed,
    }.items() if value is not None}
    if supplied and method != "mlp":
        raise ValueError("--width, --epochs, --learning-rate and --seed apply to mlp")
    parameters = {}
    if method == "mlp":
        parameters = {**selected.DEFAULTS, **supplied}
    elif method == "poly5":
        parameters["degree"] = 5
    fit_parameters = parameters if method == "mlp" else {}
    training = read_samples(directory, "train", prepared["splits"]["train"]["sha256"], task)
    dataset = identifier(prepared["dataset"])
    scene = identifier(prepared["scene"])
    output = (project_path(output) if output else
              storage("BENCH_RUNS", "runs") / dataset / scene / method / run_id())
    logging = {}
    if tensorboard:
        import_module("tensorboard")  # Check the optional dependency before reserving the run directory.
        reserve(output)
        interval = log_every or DEFAULT_LOG_EVERY
        log_dir = output / LOG_DIRECTORY
        with TrainingMetrics(log_dir) as metrics:
            print(f"TRAINING_RUN={output}\nTENSORBOARD_LOGDIR={log_dir}", flush=True)
            checkpoint = fit_model(method, selected, training, task, fit_parameters, metrics, interval)
        logging["tensorboard"] = {"log_dir": LOG_DIRECTORY}
        if method == "mlp":
            logging["tensorboard"]["log_every"] = interval
    else:
        checkpoint = fit_model(method, selected, training, task, fit_parameters)
        reserve(output)
    write_record(output, "model.json", checkpoint)
    (output / "train.log").write_text(f"{method}: fit complete\n", encoding="utf-8")
    write_record(output, "run.json", {
        "schema_version": 1, "dataset": dataset, "scene": scene, "task": task, "method": method,
        "data_dir": str(directory), "splits": prepared["splits"], "checkpoint": "model.json",
        "parameters": {"test_every": prepared["test_every"], **parameters},
        "method_sha256": sha256(Path(selected.__file__)),
        **logging,
    })
    return output


def predict_run(run, split):
    record = read_record(run, "run.json")
    task = record.get("task", "scalar")
    reference = record["splits"][split]["sha256"]
    samples = read_samples(recorded_path(record["data_dir"]), split, reference, task)
    checkpoint = read_record(run, record["checkpoint"])
    method = record["method"]
    selected = import_module(METHODS[method])
    if task == "curve":
        inputs = [row["t"] for row in samples]
        models = [(axis, f"prediction_{axis}", checkpoint["coordinates"][axis]) for axis in ("x", "y")]
    else:
        inputs = [row["x"] for row in samples]
        models = [("target", "prediction", checkpoint)]
    errors = []
    for target, prediction, model in models:
        values = (selected.predict_many(model, inputs) if method == "mlp" else
                  [selected.predict(model, x) for x in inputs])
        for sample, value in zip(samples, values, strict=True):
            if not isfinite(value):
                raise ValueError(f"Non-finite prediction for sample {sample['sample_id']}")
            sample[prediction] = value
            errors.append(abs(value - sample[target]))
    metrics = {"count": len(samples), "mae": mean(errors), "rmse": sqrt(mean(e ** 2 for e in errors))}
    return record, samples, metrics


def evaluation_record(run, record, split):
    task = record.get("task", "scalar")
    return {
        "run": str(run), "dataset": record["dataset"], "scene": record["scene"], "method": record["method"],
        "split": split, "task": task, "reference_sha256": record["splits"][split]["sha256"],
        "protocol": PROTOCOLS[task], "parameters": record["parameters"],
    }


def read_evaluation_metrics(output, run, record, split):
    expected = evaluation_record(run, record, split)
    saved = {"task": "scalar", "parameters": record["parameters"], **read_record(output, "evaluation.json")}
    saved["run"] = str(recorded_path(saved["run"]))
    if any(saved.get(key) != value for key, value in expected.items()):
        raise ValueError(f"Evaluation inputs do not match this run and split: {output}")
    metrics = read_record(output, "summary.json")
    if metrics["count"] != record["splits"][split]["count"] or any(
        not isfinite(metrics[name]) or metrics[name] < 0 for name in ("mae", "rmse")
    ):
        raise ValueError(f"Invalid saved evaluation metrics: {output}")
    return metrics


def evaluate(run, split, output, *, tensorboard=False):
    run = project_path(run)
    output = evaluation_directory(run, split, output)
    if tensorboard:
        import_module("tensorboard")

    if tensorboard and (output / "evaluation.json").is_file():
        record = read_record(run, "run.json")
        metrics = read_evaluation_metrics(output, run, record, split)
    else:
        record, samples, metrics = predict_run(run, split)
        metadata = evaluation_record(run, record, split)
        task = metadata["task"]
        reserve(output)
        write_csv(output / "predictions.csv", SAMPLE_COLUMNS[task] + PREDICTION_COLUMNS[task], samples)
        write_record(output, "summary.json", metrics)
        write_record(output, "evaluation.json", metadata)

    if tensorboard:
        log_dir = run / LOG_DIRECTORY
        step = record["parameters"].get("epochs", 1)
        write_evaluation(log_dir, split, step, metrics, evaluated_at=(output / "evaluation.json").stat().st_mtime)
        print(f"TENSORBOARD_LOGDIR={log_dir}")
    return output


def compare(inputs, output):
    if len(inputs) < 2:
        raise ValueError("Pass at least two runs or evaluation directories.")
    matching = ("dataset", "scene", "split", "reference_sha256", "protocol")
    expected, references, rows, fits = None, None, [], []
    for item in inputs:
        path = project_path(item)
        directory = path if (path / "evaluation.json").is_file() else path / "holdout"
        record = read_record(directory, "evaluation.json")
        identity = {key: record[key] for key in matching}
        if expected is not None and identity != expected:
            raise ValueError(f"Evaluation inputs differ in dataset, scene, split, references, or protocol: {directory}")
        expected = identity
        task = record.get("task", "scalar")
        columns = SAMPLE_COLUMNS[task]
        predictions = read_numeric_csv(directory / "predictions.csv", columns + PREDICTION_COLUMNS[task])
        sample_values = [tuple(row[key] for key in columns) for row in predictions]
        if references is not None and references != sample_values:
            raise ValueError(f"Reference rows or order differ: {directory}")
        references = sample_values

        summary = read_record(directory, "summary.json")
        if not predictions or summary["count"] != len(predictions):
            raise ValueError(f"Prediction and summary counts do not match: {directory}")
        parameters = record.get("parameters")
        if parameters is None:
            # Earlier scalar evaluations stored parameters only on the source run.
            source = Path(record["run"])
            parameters = read_record(source, "run.json").get("parameters", {}) if (source / "run.json").is_file() else {}
        label = f"{len(rows) + 1} · {record['method']}"
        if "width" in parameters and "learning_rate" in parameters:
            label += f" (width={parameters['width']}, lr={parameters['learning_rate']:g})"
        mae, rmse = summary["mae"], summary["rmse"]
        baseline = rows[0] if rows else summary
        rows.append({
            "run": record["run"], "method": record["method"], "evaluation": str(directory),
            "count": len(predictions), "mae": mae, "rmse": rmse,
            "mae_delta": mae - baseline["mae"], "rmse_delta": rmse - baseline["rmse"],
            "parameters": json.dumps(parameters, ensure_ascii=False, sort_keys=True),
        })
        fits.append((label, predictions))

    output = project_path(output) if output else storage("BENCH_COMPARISONS", "comparisons") / run_id()
    reserve(output)
    write_csv(output / "summary.csv", tuple(rows[0]), rows)
    write_report(
        output / "report.html", f"{expected['dataset']} / {expected['scene']} · 拟合比较",
        f"划分 {expected['split']} · {rows[0]['count']} 个对齐样本 · 差值相对于第一个运行",
        [fit_chart(task, fits[0][1], fits), error_chart(task, fits)],
        "指标和实际参数", ("运行", "参数", "MAE", "RMSE", "Δ MAE", "Δ RMSE"),
        [
            (label, ", ".join(f"{key}={value}" for key, value in json.loads(row["parameters"]).items()),
             f"{row['mae']:.6f}", f"{row['rmse']:.6f}", f"{row['mae_delta']:+.6f}", f"{row['rmse_delta']:+.6f}")
            for row, (label, _) in zip(rows, fits, strict=True)
        ],
    )
    write_record(output, "comparison.json", {
        "matching": expected, "evaluations": [row["evaluation"] for row in rows],
        "baseline": rows[0]["run"], "report": "report.html",
    })
    return output
