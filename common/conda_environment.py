"""Resolve the tools or method environment and run the CLI in it."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from common.runtime import ROOT, evaluation_directory, identifier, project_path, read_record


TOOLS_CONFIG = ROOT / "common" / "environment.yml"


def environment_name(config):
    for line in config.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("name:"):
            name = line[5:].partition("#")[0].strip().strip("'\"")
            if name != "base" and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", name):
                return name
            break
    raise ValueError(f"Set a named method environment in {config}.")


def find_environment(name, directories):
    # Conda resolves names in envs_dirs order, including CONDA_ENVS_PATH.
    for directory in directories:
        prefix = Path(directory) / name
        if (prefix / "conda-meta" / "history").is_file():
            return prefix
    return None


def use_command_environment(command, args):
    if os.getenv("BENCH_PYTHON"):
        return None
    if command == "train":
        method = args["method"]
    elif command == "evaluate" and args.get("tensorboard") and (
        evaluation_directory(args["run"], args["split"], args["output"]) / "evaluation.json"
    ).is_file():
        # Export from a completed evaluation using the same tools environment as the viewer.
        method = None
    elif command in ("evaluate", "view") and args.get("backend", "report") == "report":
        run = project_path(args["run"])
        if not (run / "run.json").is_file():
            return None
        method = read_record(run, "run.json")["method"]
    else:
        method = None

    conda = os.getenv("CONDA_EXE") or shutil.which("conda")
    config = TOOLS_CONFIG if method is None else ROOT / "methods" / identifier(method) / "environment.yml"
    if not conda or not config.is_file():
        return None
    name = environment_name(config)
    try:
        info = subprocess.check_output([conda, "info", "--json"], stderr=subprocess.PIPE)
    except (OSError, subprocess.CalledProcessError):
        return None
    directories = json.loads(info)["envs_dirs"]
    prefix = find_environment(name, directories)
    if prefix is None:
        if method is not None and find_environment(environment_name(TOOLS_CONFIG), directories):
            raise ValueError(f"Environment {name} is missing. Run bash scripts/setup --method {method}.")
        return None
    if Path(sys.prefix).resolve() == prefix.resolve():
        return None

    python = prefix / ("python.exe" if os.name == "nt" else "bin/python")
    print(f"CONDA_ENV={name}", file=sys.stderr, flush=True)
    # conda run applies platform-specific activation, including shared library paths.
    return subprocess.call([
        conda, "run", "--no-capture-output", "--prefix", str(prefix),
        str(python), "-m", "common.cli", *sys.argv[1:],
    ])


if __name__ == "__main__":
    try:
        print(environment_name(Path(sys.argv[1])))
    except (OSError, ValueError) as exc:
        sys.exit(f"setup: {exc}")
