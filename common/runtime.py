"""Shared paths and on-disk records for the command entry points."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]


def project_path(path):
    return (ROOT / Path(path).expanduser()).resolve()


def recorded_path(path):
    """Resolve saved paths from Windows runs when opening them on WSL's default mounts."""
    windows_path = PureWindowsPath(path)
    if os.name != "nt" and windows_path.is_absolute() and re.fullmatch(r"[a-zA-Z]:", windows_path.drive):
        path = Path("/mnt", windows_path.drive[0].lower(), *windows_path.parts[1:])
    return project_path(path)


def evaluation_directory(run, split, output):
    return project_path(output) if output else project_path(run) / ("holdout" if split == "test" else "evaluation-train")


def storage(variable, default):
    return project_path(os.getenv(variable) or default)


def identifier(value):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", value):
        raise ValueError(f"Invalid dataset or scene name: {value!r}")
    return value


def run_id():
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}-{uuid4().hex[:8]}"


def reserve(path):
    # An exclusive directory gives each invocation sole ownership of its outputs.
    try:
        path.mkdir(parents=True)
    except FileExistsError as exc:
        raise ValueError(f"Output already exists: {path}. Choose a new --output directory.") from exc


def read_record(directory, name):
    path = directory / name
    if not path.is_file():
        raise ValueError(f"Missing completed record: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def write_record(directory, name, value):
    # Publish the completion record only after its data or model files have been written.
    temporary = directory / f".{name}.tmp"
    with temporary.open("x", encoding="utf-8") as destination:
        json.dump(value, destination, ensure_ascii=False, indent=2, allow_nan=False)
        destination.write("\n")
    temporary.replace(directory / name)


def sha256(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()
