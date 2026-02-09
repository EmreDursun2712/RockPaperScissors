# Changelog

## 0.3.1 - Patch

- Removed PNG/GIF visual modes and visual mode selector from the GUI
- Removed embedded and package asset fallback system
- Standardized move rendering to emoji-only for compatibility and stability

## 0.3.0 - Sprint 3

- Added PNG/GIF asset support with emoji fallback
- Added visual mode selector (Emoji, PNG, GIF) in the GUI
- Kept throw, shuffle, and reveal animations while integrating assets
- Added embedded asset fallback bytes for offline-friendly behavior
- Added PyInstaller build entrypoint, spec, and packaging scripts
- Added GitHub Release workflow for tag-based multi-OS artifacts

## 0.2.0 - Sprint 2

- Added throw animation (inward + bounce return)
- Added reveal fade animation for final computer move
- Added pytest coverage for game logic
- Added CI workflow for lint, format, and tests

## 0.1.0 - Sprint 1

- Introduced `src/` package layout and `python -m rps` entrypoint
- Added core game logic in `src/rps/game.py`
- Added PyQt5 GUI with timer-based shuffle animation
- Added score tracking and reset controls
