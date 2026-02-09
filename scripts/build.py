"""Build the desktop app with PyInstaller."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


def remove_path(path: Path) -> None:
    if path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    build_dir = repo_root / "build"
    dist_dir = repo_root / "dist"
    dist_release_dir = repo_root / "dist-release"
    spec_path = repo_root / "rps.spec"

    for path in (build_dir, dist_dir, dist_release_dir):
        remove_path(path)

    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        str(spec_path),
    ]
    subprocess.run(command, cwd=repo_root, check=True)

    artifact_dir = dist_dir / "RockPaperScissors"
    print(f"Build complete: {artifact_dir}")


if __name__ == "__main__":
    main()
