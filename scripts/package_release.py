"""Package built artifacts into a dist-release zip."""

from __future__ import annotations

import platform
import zipfile
from pathlib import Path


def platform_tag() -> str:
    system = platform.system().lower()
    if system.startswith("darwin"):
        return "macos"
    if system.startswith("windows"):
        return "windows"
    return "linux"


def zip_path(source: Path, destination: Path) -> None:
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if source.is_file():
            zf.write(source, source.name)
            return

        for file_path in sorted(source.rglob("*")):
            if file_path.is_file():
                zf.write(file_path, file_path.relative_to(source))


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    dist_dir = repo_root / "dist"
    if not dist_dir.exists():
        raise FileNotFoundError("dist/ not found. Run scripts/build.py first.")

    artifacts = sorted(dist_dir.iterdir())
    if not artifacts:
        raise FileNotFoundError("No build artifacts found in dist/.")

    artifact = artifacts[0]
    output_dir = repo_root / "dist-release"
    output_dir.mkdir(parents=True, exist_ok=True)

    archive_name = f"{artifact.name}-{platform_tag()}.zip"
    archive_path = output_dir / archive_name
    zip_path(artifact, archive_path)
    print(f"Packaged artifact: {archive_path}")


if __name__ == "__main__":
    main()
