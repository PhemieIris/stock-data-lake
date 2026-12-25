"""Build the Lambda deployment zips (build/lambda/<name>.zip) that the pipeline stack loads from S3."""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

FUNCTIONS = ("collector", "alerter")


def build_zip(source: Path, target: Path) -> None:
    """Zip one handler file at the archive root so the handler is lambda_function.lambda_handler."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(source, arcname="lambda_function.py")


def main() -> int:
    """Build a zip for every function and return a process exit code."""
    root = Path(__file__).resolve().parents[1]
    for name in FUNCTIONS:
        source = root / "lambda" / name / "lambda_function.py"
        if not source.is_file():
            sys.stderr.write(f"Missing {source}\n")
            return 1
        target = root / "build" / "lambda" / f"{name}.zip"
        build_zip(source, target)
        sys.stdout.write(f"Built {target}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
