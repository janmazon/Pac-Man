*This project has been created as part of the 42 curriculum by aeiros-t, jcamarer.*

<p align="center">
  <img src="assets/title.png" alt="Pac-Man Title" width="480"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+"/>
  <img src="https://img.shields.io/badge/Pygame-Graphics-00A86B?style=for-the-badge" alt="Pygame"/>
  <img src="https://img.shields.io/badge/Mypy-Strict-2A6DB2?style=for-the-badge" alt="Mypy Strict"/>
  <img src="https://img.shields.io/badge/Flake8-Compliant-4B8BBE?style=for-the-badge" alt="Flake8"/>
  <img src="https://img.shields.io/badge/Packaging-PyInstaller-FFCC00?style=for-the-badge" alt="PyInstaller"/>
</p>

---

## Table of Contents

1. [Description](#description)
2. [Screenshots](#screenshots)
3. [Instructions](#instructions)
4. [Configuration](#configuration)
5. [Highscore](#highscore)
6. [Maze Generation](#maze-generation)
7. [Implementation](#implementation)
8. [General Software Architecture](#general-software-architecture)
9. [Project Management](#project-management)
10. [Resources](#resources)

---

## Description

**Pac-Man** is a modern, modular recreation of the 1980 Namco arcade classic built in Python using object-oriented design and Pygame. The goal of the project is to deliver a complete, resilient, and distributable game that integrates an external maze generator (`A-Maze-ing`), supports comment-enabled JSON configuration with strict fault tolerance, persists player highscores, and packages cleanly into a standalone executable for distribution on Itch.io.

### Key Features

- **Multi-level progression:** Level 1 is generated from a fixed seed for reproducibility, followed by randomly generated mazes across subsequent levels.
- **Classic Arcade Mechanics:** Pacgums (Pellets), corner Super-Pacgums (Super Pellets), frightened ghost mode with escalating combo multipliers (`x1`, `x2`, `x4`, `x8`), lives, level timers, and pause/resume support.
- **Distinct Ghost Personalities:** Autonomous ghosts with dedicated targeting behaviors (Blinky, Pinky, Inky, and Clyde).
- **Fault-Tolerant Configuration:** Custom JSON-with-comments parser (`#`, `//`, `/* ... */`) that validates, clamps, and safely falls back to defaults without ever crashing.
- **Persistent Top-10 Highscore System:** Validated with Pydantic and stored locally in JSON format.
- **Evaluation Cheat Mode:** Built-in keyboard shortcuts with live terminal feedback to streamline peer review and testing.
- **Standalone Distribution:** Packaged with PyInstaller (`--onedir`) and playable directly from Itch.io.

---

## Screenshots

| Main Menu | Gameplay & HUD |
| :---: | :---: |
| ![Main Menu](docs/screenshots/main_menu.png) | ![Gameplay](docs/screenshots/gameplay.png) |

| Frightened Mode | Highscores |
| :---: | :---: |
| ![Frightened Mode](docs/screenshots/frightened_mode.png) | ![Highscores](docs/screenshots/highscores.png) |

---

## Instructions

### Play on Itch.io (Packaged Build)

A standalone, ready-to-play build is hosted on Itch.io:

**Itch.io Build:** https://janmazon.itch.io/pac-man-inky-blinky

1. Download and extract the `.zip` archive.
2. Double-click the `pac-man` executable (loads `config.json` from the same folder), or run it from a terminal:
   ```bash
   ./pac-man
   ./pac-man path/to/config.json
   ```
3. Refer to the included `INSTRUCTIONS.txt` inside the package for controls and configuration details.

### Run from Source

#### Prerequisites

- **Python 3.10+**
- **[uv](https://docs.astral.sh/uv/)** (recommended package manager) or `pip`

#### Installation & Execution

```bash
# 1. Install dependencies and the assigned A-Maze-ing package
make install

# 2. Run the game with the default configuration file
make run

# 3. Run the game via Makefile with a custom configuration file
make run CONFIG=<filename.json>
```

You can also run the entrypoint directly with any `.json` configuration file using `uv` or after activating the virtual environment created by `make install`:

```bash
# Using uv
uv run python pac-man.py <filename.json>

# Or with the virtual environment activated
source .venv/bin/activate
python3 pac-man.py config.json
```

#### Available Makefile Rules

| Command | Description |
| :--- | :--- |
| `make install` | Installs project dependencies and the local `mazegenerator` package via `uv`. |
| `make run` | Launches the game using `config.json` (or a custom `CONFIG=<filename.json>`). |
| `make debug` | Runs `pac-man.py` under Python's built-in debugger (`pdb`). |
| `make lint` | Runs `flake8` and `mypy` with the mandatory type-checking flags. |
| `make lint-strict` | Runs `flake8` and `mypy --strict`. |
| `make clean` | Removes caches and temporary artifacts (`__pycache__`, `.mypy_cache`, etc.). |

#### Regenerating the Standalone Package

The PyInstaller specification (`pac-man.spec`) and build script (`package.sh`) are stored at the repository root:

```bash
./package.sh
```

This builds the `--onedir` bundle, copies `config.json` and `INSTRUCTIONS.txt` alongside the executable, and produces `dist/pac-man-linux.zip`.

### Controls

| Action | Keys |
| :--- | :--- |
| Move Pac-Man / Navigate Menus | `Arrow Keys` or `W` `A` `S` `D` |
| Confirm / Select | `Enter` |
| Pause / Resume | `Space` or `Esc` |
| Back (Submenus) | `Esc` |

### Cheat Mode (Peer-Review & Testing)

Available during gameplay (active states are printed to the terminal):

| Key | Effect |
| :--- | :--- |
| `L` | Skip current level immediately |
| `I` | Toggle invincibility (ON / OFF) |
| `F` | Toggle ghost freeze (ON / OFF) |
| `U` | Add an extra life |
| `P` | Toggle Pac-Man speed boost (ON / OFF) |
| `O` | Trigger instant Game Over |

---

## Configuration

The game is configured via a JSON file passed as a CLI argument (`python3 pac-man.py config.json`). When running the packaged binary without arguments, it automatically loads `config.json` from the executable's directory.

### Comment Support

The custom parser (`src/utils/parser.py`) strips comments before decoding JSON, supporting:
- Hash comments (`# ...`)
- C++ single-line comments (`// ...`)
- C multi-line comments (`/* ... */`)

### Example `config.json`

```jsonc
# Pac-Man configuration
{
    // Persistent highscore file location
    "highscore_filename": "data/highscores.json",

    # Player & scoring parameters
    "lives": 3,
    "points_pellet": 10,
    "points_superpellet": 50,
    "points_ghost": 200,
    "frightened_duration": 10.0,
    "level_max_time": 300,
    "seed": 42,

    /* Level definitions (10 levels minimum; odd dimensions: width 19–51, height 11–35) */
    "levels": [
        { "width": 19, "height": 11 },
        { "width": 19, "height": 11 },
        { "width": 23, "height": 13 },
        { "width": 23, "height": 13 },
        { "width": 23, "height": 13 },
        { "width": 27, "height": 15 },
        { "width": 27, "height": 15 },
        { "width": 27, "height": 15 },
        { "width": 31, "height": 17 },
        { "width": 31, "height": 17 }
    ]
}
```

### Keys, Defaults & Fault Handling

Any missing key, wrong type, `NaN`/`Infinity` value, or out-of-range number is **clamped or replaced with a safe default**, logged clearly to the terminal, and execution continues without crashing. Unknown keys are silently ignored.

| Key | Type | Default | Notes |
| :--- | :--- | :--- | :--- |
| `highscore_filename` | `str` | `"data/highscores.json"` | Relative paths resolve against the project/executable root. |
| `lives` | `int` | `3` | Starting player lives (validated positive integer). |
| `points_pellet` | `int` | `10` | Points awarded per standard pellet. |
| `points_superpellet` | `int` | `50` | Points awarded per corner super pellet. |
| `points_ghost` | `int` | `200` | Base points for eating a frightened ghost (multiplied per combo). |
| `frightened_duration` | `float` | `10.0` | Duration (seconds) that ghosts remain edible. |
| `level_max_time` | `float` | `300.0` | Time limit (seconds) per level. |
| `seed` | `int` | `42` | Fixed seed used for Level 1. |
| `levels` | `list[dict]` | 10 default levels | List of `{ "width": int, "height": int }` definitions. |

---

## Highscore

### How It Works

- **Storage:** Scores are persisted in a human-readable JSON file configured via `highscore_filename` (default: `data/highscores.json`).
- **Validation:** Each entry is validated using a Pydantic model (`src/models/highscore.py`) enforcing:
  - **Player Name:** 1–10 characters, alphanumeric and spaces only.
  - **Score:** Non-negative integer.
- **Ranking:** Only the **Top 10** highest scores are kept, sorted in descending order.
- **Lifecycle:** Highscores are loaded at startup, displayed in the Main Menu / Highscores screen, and updated whenever a game finishes (Victory or Game Over) after the player enters their name.
- **Fault Tolerance & Path Resolution:** Missing, empty, or corrupted files safely fall back to an empty leaderboard without crashing. Relative paths are resolved against the repository root (source mode) or the executable directory (PyInstaller frozen mode), ensuring consistent persistence regardless of the working directory.

### Why This Design?

We chose a local JSON file paired with Pydantic validation over a relational database because it requires zero external services, works seamlessly inside a portable Itch.io bundle, is easy to inspect during peer review, and guarantees strict schema validation against manual edits or corrupted files.

---

## Maze Generation

This project integrates the assigned external **A-Maze-ing** package (`mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl`) **without modifying its source code**.

- **Integration & Decoding:** `MazeGenerator` is invoked from the screen controllers (`src/controller/main_menu_screen.py` for Level 1 and `src/controller/game_screen.py` for subsequent levels). `Maze` (`src/models/maze.py`) and `Cell` (`src/models/cell.py`) then decode the returned wall-bitmask matrix (including the central `42` pattern) into our internal grid, isolating the rest of the game from how the external generator works.
- **Pac-Man Corridors (`PERFECT=False`):** The generator is invoked with `PERFECT=False` so the resulting maze contains loops and alternate routes rather than dead-end-only trees, matching classic Pac-Man gameplay.
- **Seed Strategy:** Level 1 uses the configured `seed` from `config.json` for deterministic evaluation; every subsequent level generates a new random seed.
- **Error Handling:** If the external package raises an exception or produces an unexpected structure, the error is caught and handled gracefully without exposing a Python traceback.

---

## Implementation

### Core Game Loop & Phases

The main loop (`src/controller/app.py`) runs at a fixed target frame rate (60 FPS) using delta-time (`dt`) updates. `GameScreen` (`src/controller/game_screen.py`) manages gameplay phases (`READY`, `WAITING`, `PLAYING`, `HIT`, `LEVEL_COMPLETE`), ensuring smooth transitions when starting a level, losing a life, or advancing to the next maze.

### Player & Collectibles

- **Pac-Man (`src/models/pacman.py`):** Grid-aligned corridor movement with input buffering for responsive turns, 4-direction sprite animation, lives tracking, and invincibility/speed cheat flags.
- **Pellets & Super-Pellets:** Standard pellets populate walkable corridors; 4 Super-Pellets are placed in the maze corners. Eating a Super-Pellet triggers **Frightened Mode**, making ghosts vulnerable and resetting the combo multiplier (`x1`, `x2`, `x4`, `x8`).

### Ghost AI & States

Ghosts (`src/models/ghosts.py`) are instantiated via `GhostFactory` (`src/factories/ghost_factory.py`) and transition between **Chase**, **Frightened** (fleeing from Pac-Man), and **Eaten/Respawning** (returning to their corner and resetting state/timers after a cooldown):

- **Blinky (Red):** Direct chaser — targets Pac-Man's current tile.
- **Pinky (Pink):** Ambusher — targets tiles ahead of Pac-Man's current heading to cut off escape routes.
- **Clyde (Orange):** Shy/erratic — chases Pac-Man when Pac-Man is far away and retreats toward its corner when too close.
- **Inky (Cyan):** Unpredictable flanker — computes its target by doubling the vector from Blinky to a tile ahead of Pac-Man, trapping the player in pincer movements.

### Cross-Platform Asset & Path Management

`AssetManager` (`src/utils/asset_manager.py`) caches loaded surfaces and sprite sheets, resolving paths dynamically via `sys._MEIPASS` (the internal folder where PyInstaller stores bundled files at runtime) when frozen by PyInstaller or relative to the project root when executed from source.

---

## General Software Architecture

The project follows a clean **Model–View–Controller (MVC)** architecture combined with a **Screen Manager** state machine and a **Factory** pattern for ghost creation.

```text
Pac-Man/
├── pac-man.py                  # Entry point (CLI & frozen config resolution)
├── config.json                 # Default game configuration (JSON with comments)
├── Makefile                    # Automation (install, run, debug, lint, clean)
├── pac-man.spec                # PyInstaller build specification
├── package.sh                  # Automated packaging script for Itch.io
├── INSTRUCTIONS.txt            # In-package user instructions
├── assets/                     # Sprites, backgrounds, and UI graphics
├── docs/                       # Project management docs & screenshots
├── mazegenerator-00001/        # Assigned external A-Maze-ing package
└── src/
    ├── __init__.py
    ├── controller/             # App loop, ScreenManager, and screen controllers
    │   ├── __init__.py
    │   ├── app.py
    │   ├── screen.py
    │   ├── screen_manager.py
    │   ├── main_menu_screen.py
    │   ├── game_screen.py
    │   ├── pause_screen.py
    │   ├── highscores_screen.py
    │   ├── instructions_screen.py
    │   └── finish_game_screen.py
    ├── models/                 # Pure game state & domain logic
    │   ├── __init__.py
    │   ├── config.py
    │   ├── maze.py
    │   ├── cell.py
    │   ├── level.py
    │   ├── pacman.py
    │   ├── ghosts.py
    │   ├── directions.py
    │   └── highscore.py
    ├── view/                   # Pygame rendering views (decoupled from logic)
    │   ├── __init__.py
    │   ├── main_menu_view.py
    │   ├── game_view.py
    │   ├── pause_view.py
    │   ├── highscores_view.py
    │   ├── instructions_view.py
    │   └── finish_game_view.py
    ├── factories/              # Object creation
    │   ├── __init__.py
    │   └── ghost_factory.py
    └── utils/                  # Configuration parser & asset loader
        ├── __init__.py
        ├── parser.py
        └── asset_manager.py
```

### Component Relationships

```text
pac-man.py
   ├── Parser (src/utils/parser.py) ──► Config & Highscores
   └── App (src/controller/app.py)
          └── ScreenManager
                 ├── MainMenuScreen      ──► MainMenuView
                 ├── GameScreen          ──► GameView + Level (Maze, PacMan, Ghosts via GhostFactory)
                 ├── PauseScreen         ──► PauseView
                 ├── HighscoresScreen    ──► HighscoresView
                 ├── InstructionsScreen  ──► InstructionsView
                 └── FinishGameScreen    ──► FinishGameView + Parser.save_highscores()
```

---

## Project Management

We planned and tracked the project using an **agile five-sprint workflow** over six weeks (Nov 9 – Dec 20, 2026), working in parallel across two dedicated feature branches (`inky` and `blinky`) with frequent merges. Full project management documentation is maintained in [`docs/`](docs/):

| Document | Description |
| :--- | :--- |
| [**Project Timeline & Progress**](docs/project_timeline.md) | Initial five-sprint plan, actual sprint-by-sprint evolution, and planned vs. actual comparison. |
| [**Gantt Chart**](docs/gantt_chart.md) | Visual Mermaid schedule of the initial project plan across all five sprints. |
| [**Team Organization & Task Distribution**](docs/task_division.md) | Branch workflow, responsibilities by member, responsibility matrix, and development timeline. |
| [**Technical Decisions**](docs/technical_decisions.md) | Key architectural, engine, AI, configuration parsing, persistence, and packaging choices. |
| [**Risk Analysis**](docs/risk_analysis.md) | Technical, delivery, and team risks with likelihood/impact ratings, mitigations, and residual risks. |
| [**Acceptance Test Plan**](docs/acceptance_test_plan.md) | Functional test cases (CLI, config, gameplay, AI, cheats, highscores, packaging) and resolved edge cases. |

---

## Resources

### Technical References

- [Python 3 Official Documentation](https://docs.python.org/3/)
- [Pygame Documentation](https://www.pygame.org/docs/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [PyInstaller Manual](https://pyinstaller.org/en/stable/)
- [The Pac-Man Dossier — Jamey Pittman](https://www.gamedeveloper.com/design/the-pac-man-dossier) (classic ghost AI mechanics and scoring rules)

### AI Usage Disclosure

In accordance with the 42 AI guidelines, AI tools were used as learning and productivity aids, with all generated suggestions critically reviewed, tested, and understood:

- **ChatGPT:** Generation of custom visual assets and sprites (`assets/`).
- **Claude & Gemini:** Clarifying Python/Pygame concepts, discussing architectural trade-offs, debugging edge cases, and assisting with structuring and drafting project documentation (`README.md`, packaging instructions, and `docs/` files).