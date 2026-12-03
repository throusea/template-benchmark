"""Public CLI options for the experiment commands."""

import argparse
from pathlib import Path

from common import experiment
from common.conda_environment import use_command_environment
from common.runtime import evaluation_directory
from common.tensorboard_support import DEFAULT_LOG_EVERY
from common.view import view


def add_output(parser):
    parser.add_argument("--output", type=Path, help="Change the output directory")


def main():
    parser = argparse.ArgumentParser(prog="bash scripts")
    commands = parser.add_subparsers(dest="command", required=True)

    prepare = commands.add_parser("prepare", prog="bash scripts/prepare",
                                  description="Split raw samples into prepared training and test data.")
    prepare.add_argument("--dataset", required=True, help="Dataset name")
    prepare.add_argument("--scene", required=True, help="Name of the experiment case")
    prepare.add_argument("--source", type=Path, help="CSV with x,y or t,x,y (default: data/DATASET/SCENE/raw.csv)")
    prepare.add_argument("--test-every", type=int, default=4, help="Put every Nth row in the test split (default: 4)")
    add_output(prepare)
    prepare.set_defaults(operation=experiment.prepare, result="DATA")

    train = commands.add_parser("train", prog="bash scripts/train",
                                description="Fit a method to one prepared scene and save its run.")
    train.add_argument("--method", choices=experiment.METHODS, required=True, help="Method to fit")
    train.add_argument("--dataset", help="Dataset name, used with --scene")
    train.add_argument("--scene", help="Experiment case, used with --dataset")
    train.add_argument("--data-dir", type=Path, help="Prepared directory printed by prepare")
    train.add_argument("--width", type=int, help="MLP units per hidden layer (default: 32)")
    train.add_argument("--epochs", type=int, help="MLP training epochs (default: 2000)")
    train.add_argument("--learning-rate", type=float, help="MLP Adam learning rate (default: 0.01)")
    train.add_argument("--seed", type=int, help="MLP seed (default: 7)")
    train.add_argument("--tensorboard", action="store_true", help="Write training scalars to RUN/tensorboard/")
    train.add_argument("--log-every", type=int,
                       help=f"Epoch interval for MLP TensorBoard logging (default: {DEFAULT_LOG_EVERY})")
    add_output(train)
    train.set_defaults(operation=experiment.train, result="RUN")

    evaluate = commands.add_parser("evaluate", prog="bash scripts/evaluate",
                                   description="Score one run against the selected split.")
    evaluate.add_argument("run", type=Path, help="Run directory printed by train")
    evaluate.add_argument("--split", choices=experiment.SPLITS, default="test", help="Data split (default: test)")
    evaluate.add_argument("--tensorboard", action="store_true",
                          help="Log evaluation metrics to RUN/tensorboard/, reusing a completed evaluation if present")
    add_output(evaluate)
    evaluate.set_defaults(operation=experiment.evaluate, result="EVALUATION")

    viewer = commands.add_parser("view", prog="bash scripts/view",
                                 description="Export a fitted-run report or serve TensorBoard training curves.")
    viewer.add_argument("run", metavar="RUN_OR_LOG_ROOT", type=Path,
                        help="Run directory, or a common log root for the TensorBoard backend")
    viewer.add_argument("--backend", choices=("report", "tensorboard"), default="report",
                        help="Viewer to open (default: report)")
    viewer.add_argument("--split", choices=experiment.SPLITS, help="Report data split (default: test)")
    viewer.add_argument("--port", type=int, help="TensorBoard port on localhost (default: automatic)")
    add_output(viewer)
    viewer.set_defaults(operation=view, result="VIEW")

    compare = commands.add_parser("compare", prog="bash scripts/compare",
                                  description="Compare scores from runs with matched evaluation inputs.")
    compare.add_argument("inputs", metavar="RUN_OR_EVALUATION", type=Path, nargs="+",
                         help="At least two run directories or explicit evaluation directories")
    add_output(compare)
    compare.set_defaults(operation=experiment.compare, result="COMPARISON")

    args = vars(parser.parse_args())
    operation, result = args.pop("operation"), args.pop("result")
    command_name = args.pop("command")
    command = commands.choices[command_name]
    try:
        status = use_command_environment(command_name, args)
        if status is not None:
            raise SystemExit(status)
        if command_name == "evaluate" and args["tensorboard"]:
            directory = evaluation_directory(args["run"], args["split"], args["output"])
            if not (directory / "evaluation.json").is_file():
                # Score in the method environment, then export the saved metrics in the tools environment.
                experiment.evaluate(args["run"], args["split"], args["output"])
                status = use_command_environment(command_name, args)
                if status is not None:
                    raise SystemExit(status)
        path = operation(**args)
    except ModuleNotFoundError as exc:
        if exc.name == "tensorboard":
            command.error("Prepare TensorBoard with bash scripts/setup --all --tensorboard, "
                          "or install requirements-tensorboard.txt for your own interpreter.")
        if exc.name != "numpy":
            raise
        command.error("This method requires NumPy. Run bash scripts/setup --all --update, "
                      "or install NumPy for your own interpreter.")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        command.error(str(exc))
    if path is not None:
        print(f"{result}={path}")


if __name__ == "__main__":
    main()
