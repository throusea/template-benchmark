"""Create an independent benchmark project from this starter directory."""

import argparse
import json
from pathlib import Path
import shutil


TEMPLATE = Path(__file__).resolve().parents[1]
SOURCE_DIRS = ("common", "methods", "scripts", "docs", "tools")
ROOT_FILES = (".gitignore", ".gitattributes", "AGENTS.md", "README.md", "mkdocs.yml",
              "requirements-docs.txt", "requirements-tensorboard.txt")
STARTER_FILES = (
    "data/demo/linear/raw.csv", "data/curves/woven/raw.csv", "data/curves/swirl/raw.csv",
    "third_party/README.md", "runs/.gitkeep", "comparisons/.gitkeep",
)


def create_project(destination, name):
    if destination.is_relative_to(TEMPLATE):
        raise ValueError("Choose a destination outside the template directory.")
    if not name or len(name.splitlines()) != 1:
        raise ValueError("The project name must be a single nonempty line.")
    destination.mkdir(parents=True)
    # Copy only starter files so prior runs and local dependencies stay out of new projects.
    for directory in SOURCE_DIRS:
        shutil.copytree(TEMPLATE / directory, destination / directory,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".venv"))
    for item in ROOT_FILES + STARTER_FILES:
        target = destination / item
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(TEMPLATE / item, target)

    for item in ("README.md", "docs/index.md", "mkdocs.yml"):
        path = destination / item
        _, rest = path.read_text(encoding="utf-8").split("\n", 1)
        heading = f"# {name}" if item != "mkdocs.yml" else f"site_name: {json.dumps(name + ' 命令手册', ensure_ascii=False)}"
        path.write_text(f"{heading}\n{rest}", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="Path to a new project directory")
    parser.add_argument("--name", help="Display name used by README and the web manual")
    args = parser.parse_args()
    destination = args.destination.expanduser().resolve()
    name = destination.name if args.name is None else args.name.strip()
    try:
        create_project(destination, name)
    except FileExistsError:
        parser.error(f"Destination already exists: {destination}")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"PROJECT={destination}")


if __name__ == "__main__":
    main()
