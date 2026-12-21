# Acceptance Test Plan

This document outlines the functional verification performed before submission to ensure that the game meets all subject requirements, handles invalid inputs gracefully, and runs reliably both from source and as a packaged build.

## Test Environment

- **OS:** Linux
- **Runtime:** Python 3.10+ managed via `uv` and `Makefile`
- **External Dependency:** Assigned `mazegenerator-2.1.0` wheel (unmodified)
- **Verification Modes:** Source execution (`make run`, `pac-man.py`) and unpacked PyInstaller `--onedir` bundle tested in an isolated `/tmp` directory

## Functional Test Cases

| ID | Category | Test Case | Expected Result | Status |
| :--- | :--- | :--- | :--- | :---: |
| **AT-01** | **CLI & Config** | Launch with default `config.json` and with a custom path (`./pac-man path/to/config.json`). | Game loads the specified configuration and starts cleanly without tracebacks. | Pass |
| **AT-02** | **CLI & Config** | Provide a config file containing `#`, `//`, and `/* */` comments, unknown keys, out-of-range values, `NaN`/`Infinity`, even maze sizes, or fewer than 10 levels. | Comments are stripped safely, invalid values fall back to clamped defaults with warnings, dimensions are adjusted to odd bounds, and levels are padded to 10. | Pass |
| **AT-03** | **CLI & Config** | Pass a missing file path or malformed JSON. | Program prints a clear error message and exits cleanly without a Python traceback. | Pass |
| **AT-04** | **Maze & UI** | Generate levels across multiple seeds/sizes and resize the window dynamically. | Central `42` block is rendered and non-walkable; walls, HUD, and overlays scale cleanly without crashing. | Pass |
| **AT-05** | **Screen Flow** | Navigate across `MainMenu`, `Game`, `Pause`, `Instructions`, `FinishGame` (Victory/Defeat), and `Highscores`. | Overlay screens (`Pause`, `Instructions`) preserve gameplay state on return; full loop back to main menu works without stale state. | Pass |
| **AT-06** | **Core Gameplay** | Move Pac-Man, eat pellets/super-pellets, lose lives, and clear a level. | Input buffering and smooth interpolation work; timer starts on first movement (`WAITING` → `PLAYING`); life loss triggers `HIT` reset; clearing pellets advances to the next level (`LEVEL_COMPLETE`). | Pass |
| **AT-07** | **Ghost AI & States** | Observe Blinky, Pinky, Inky, and Clyde in normal, `FRIGHTENED`, and `EATEN` states. | Each ghost follows its distinct targeting strategy via BFS without looping on walls; frightened ghosts flee and award escalating combo points; eaten ghosts return to their spawn corner and ignore super-pellets while returning. | Pass |
| **AT-08** | **Cheat Mode** | Trigger evaluation cheat shortcuts during gameplay (ghost freeze, level skip, instant game over). | Each cheat responds immediately, logs feedback to the terminal, and transitions cleanly without corrupting game state. | Pass |
| **AT-09** | **Highscores** | Save valid/invalid player names, test with a missing `highscores.json`, and test with corrupted JSON. | Names follow Pydantic validation (1–10 alphanumeric/space characters, non-negative score), only top 10 persist, and missing/corrupted files fall back to an empty list without crashing. | Pass |
| **AT-10** | **Packaging & Itch.io** | Build with `./package.sh`, extract `dist/pac-man-linux.zip` into `/tmp`, run `./pac-man` from outside the repo, and verify the Itch.io download link in incognito mode. | Assets load via `sys._MEIPASS`, `config.json` and `highscores.json` resolve relative to the executable, level 2 generates correctly, and the unlisted/restricted Itch.io link downloads without login. | Pass |
| **AT-11** | **Code Quality** | Run `make lint` and `make lint-strict` (`flake8` and `mypy --strict`). | Zero style or strict typing errors across the codebase. | Pass |

## Notable Bugs & Edge Cases Resolved

| Issue | Root Cause | Resolution |
| :--- | :--- | :--- |
| **Eaten ghosts re-entering `FRIGHTENED` mode** | Eating a second super-pellet affected ghosts currently returning to their respawn corner. | Protected `EATEN` ghosts from transitioning back to `FRIGHTENED` until respawn completes. |
| **Ghosts targeting unwalkable tiles** | Offset chase targets (e.g., Pinky/Inky) could land inside walls or the central `42` block. | Validated every target tile with `is_walkable`, falling back to Pac-Man's current cell. |
| **State desync after losing a life** | Ghosts and timers did not fully reset on collision, and the final life (`0`) transition behaved inconsistently. | Centralized hit recovery resets for Pac-Man and all ghosts and aligned last-life game-over handling. |
| **Broken paths in packaged builds** | Relative paths failed when launching the PyInstaller binary from a different working directory. | Split path resolution between `sys._MEIPASS` (bundled assets) and `Path(sys.executable).parent` (`config.json` and `highscores.json`). |
| **Non-finite floats breaking config validation** | Standard JSON parsers in Python accept `NaN` and `Infinity`, bypassing numeric range checks. | Added explicit finite-value validation in `Parser` to fall back to safe defaults. |