"""Write training and evaluation scalars and serve TensorBoard on loopback."""

from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import sleep, time

from common.runtime import project_path


LOG_DIRECTORY = "tensorboard"
DEFAULT_LOG_EVERY = 25


def scalar_event(step, values, wall_time):
    from tensorboard.compat.proto.event_pb2 import Event
    from tensorboard.compat.proto.summary_pb2 import Summary

    return Event(wall_time=wall_time, step=step, summary=Summary(value=[
        Summary.Value(tag=tag, simple_value=value) for tag, value in values.items()
    ]))


class TrainingMetrics:
    def __init__(self, directory):
        from tensorboard.summary.writer.event_file_writer import EventFileWriter

        self.writer = EventFileWriter(str(directory), flush_secs=5)
        self.x_by_epoch = {}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.writer.close()

    def record(self, axis, epoch, mse):
        values = {f"train/mse_{axis}" if axis else "train/mse": mse}
        # Curves fit x and y in separate loops. Pair measurements by optimizer step.
        if axis == "x":
            self.x_by_epoch[epoch] = mse
        elif axis == "y":
            values["train/mse"] = (self.x_by_epoch.pop(epoch) + mse) / 2
        self.writer.add_event(scalar_event(epoch, values, wall_time=time()))


def write_evaluation(directory, split, step, metrics, evaluated_at):
    from tensorboard.compat.proto.event_pb2 import Event
    from tensorboard.summary.writer.record_writer import RecordWriter

    values = {f"eval/{split}/{name}": metrics[name] for name in ("mae", "rmse")}
    data = BytesIO()
    writer = RecordWriter(data)
    writer.write(Event(wall_time=evaluated_at, file_version="brain.Event:2").SerializeToString())
    writer.write(scalar_event(step, values, wall_time=evaluated_at).SerializeToString())
    contents = data.getvalue()

    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"events.out.tfevents.eval-{split}"
    if target.is_file() and target.read_bytes() == contents:
        return
    # Publish one complete snapshot per split. TensorBoard only sees the final event filename.
    with NamedTemporaryFile(dir=directory, prefix=".evaluation-", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(contents)
            stream.close()
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)


def serve(path, port):
    from tensorboard import program

    directory = project_path(path)
    if (directory / LOG_DIRECTORY).is_dir():
        directory /= LOG_DIRECTORY
    if not any(candidate.is_file() for candidate in directory.rglob("events.out.tfevents.*")):
        raise ValueError(f"No TensorBoard events in {directory}. Use --tensorboard with train or evaluate, "
                         "then pass the run or its parent.")
    if port is not None and not 0 <= port <= 65535:
        raise ValueError("--port must be between 0 (automatic) and 65535.")

    dashboard = program.TensorBoard()
    dashboard.configure(argv=[None, "--logdir", str(directory), "--host", "127.0.0.1", "--port", str(port or 0)])
    try:
        url = dashboard.launch()
    except program.TensorBoardServerException as exc:
        raise ValueError(str(exc)) from exc
    print(f"VIEW={url}", flush=True)
    # TensorBoard's Python API serves from a daemon thread. Keep the CLI in the foreground.
    try:
        while True:
            sleep(3600)
    except KeyboardInterrupt:
        pass
