# rock-paper-scissors-gui

Rock Paper Scissors is a desktop game built with Python and PyQt5 using a clean
`src/` package layout. Core game rules live in a pure logic module, while the
GUI uses timer and property animations for responsive gameplay.

## Features

- PyQt5 desktop GUI with cross-platform layout
- Throw animation (both hands move inward and bounce back)
- QTimer-based shuffle animation for computer choice
- Reveal fade animation for final computer choice
- Emoji-only move display
- Score tracking and safe mid-round reset
- `python -m rps` entry point

## Requirements

- Python 3.11+
- PyQt5

## Setup

1. Create and activate a virtual environment:
   - macOS/Linux:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   - Windows (PowerShell):
     ```powershell
     py -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
2. Install the app:
   ```bash
   pip install -e .
   ```

## Run

```bash
python -m rps
```

## Development

Install development dependencies:

```bash
pip install -e ".[dev]"
```

Run checks:

```bash
ruff check .
black --check .
pytest
```

## Build

Install build tooling:

```bash
pip install -e ".[build]"
```

Build with PyInstaller:

```bash
python scripts/build.py
```

Package release zip:

```bash
python scripts/package_release.py
```

## Release

Tag and push a release:

```bash
git tag v0.3.1
git push --tags
```

The GitHub Release workflow builds artifacts on macOS, Windows, and Linux, then
attaches zipped outputs from `dist-release/` to the tag release.
