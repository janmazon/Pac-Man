# Pac-Man — Project Management Documentation

**Authors:** `aeiros-t`, `jcamarer`  
**Curriculum:** 42  
**Project Period:** November 13, 2026 – December 14, 2026  

---

## 1. Project Planning & Progress Tracking

### 1.1 Methodology
The project was managed using an **iterative, milestone-driven approach** structured into four weekly phases. Tasks were divided by architectural responsibility and tracked through frequent commits, dedicated feature branches (`blinky` and `inky`), and regular integration merges.

### 1.2 Timeline (Gantt Chart)

```mermaid
gantt
    title Pac-Man Development Timeline (Planned vs. Actual)
    dateFormat  YYYY-MM-DD
    section Phase 1: Foundation
    Models, Maze & Mypy setup           :done, p1a, 2026-11-13, 2026-11-17
    Window Resizing & Initial Assets    :done, p1b, 2026-11-17, 2026-11-19
    section Phase 2: Architecture & Core
    MVC Refactor & ScreenManager        :done, p2a, 2026-11-20, 2026-11-23
    AssetManager, HUD & Highscores      :done, p2b, 2026-11-23, 2026-11-25
    Smooth Pac-Man Movement & Pellets   :done, p2c, 2026-11-24, 2026-11-26
    section Phase 3: Gameplay & Polish
    Collisions, Lives & Cheats          :done, p3a, 2026-11-27, 2026-12-02
    Ghost States, Instructions & UI     :done, p3b, 2026-12-02, 2026-12-05
    section Phase 4: Config, AI & Delivery
    JSON Config Parser & GameConfig DI  :done, p4a, 2026-12-09, 2026-12-10
    FloodFill Respawn & BFS Pathfinding :done, p4b, 2026-12-09, 2026-12-11
    Documentation, Testing & Packaging  :active, p4c, 2026-12-12, 2026-12-14
```

### 1.3 Planned vs. Actual Progress Tracking

| Phase | Planned Deliverables | Planned Window | Actual Completion | Status & Variance Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Foundation** | Maze integration, base entities (`PacMan`, `Ghost`, `Maze`), `Makefile`, `mypy --strict` setup, initial Pygame rendering. | Nov 13 – Nov 18 | Nov 13 – Nov 19 | **Completed (+1 day).** Extra time spent aligning sprite dimensions and fixing `Maze.getCell` coordinates. |
| **Phase 2: Architecture & Core** | MVC separation, `ScreenManager`, `GhostFactory`, `MainMenu` / `Pause` / `Highscores` screens, `AssetManager`, HUD, pellet consumption, Pac-Man movement. | Nov 19 – Nov 26 | Nov 20 – Nov 26 | **On schedule.** Smooth tile-to-tile movement and dynamic scaling required iterative tuning. |
| **Phase 3: Gameplay & Polish** | Ghost collisions, life loss, cheat mode, `FRIGHTENED`/`EDIBLE` states, `FinishGame` & `Instructions` screens, highscore saving. | Nov 27 – Dec 5 | Nov 27 – Dec 5 | **On schedule.** Included refactoring `Directions` into its own module and changing pause trigger from `ESC` to `SPACE`. |
| **Phase 4: Config, AI & Delivery** | Fault-tolerant JSON config parser (`#`, `//`, `/* */`), `GameConfig` injection, advanced ghost pathfinding (`FloodFill`, `BFS`), docs & packaging. | Dec 6 – Dec 14 | Dec 9 – Dec 14 | **In finalization.** Brief pause between Dec 5 and Dec 9; recovered by parallelizing `Parser`/`GameConfig` (`jcamarer`) and `FloodFill`/`BFS` (`aeiros-t`). |

---

## 2. Project Analysis & Technical Choices

### 2.1 Software Architecture (MVC + Screen Stack)
* **Choice:** Model-View-Controller (MVC) pattern combined with a stack-based `ScreenManager`.
* **Rationale:** Separating game state (`src/models`), rendering (`src/view`), and input/loop control (`src/controller`) allowed both team members to work in parallel with minimal overlap. The stack-based `ScreenManager` cleanly supports overlays like `PauseScreen` and `InstructionsScreen` without destroying the underlying `GameScreen` state.

### 2.2 Centralized Asset Management (`AssetManager`)
* **Choice:** Preload all sprites, spritesheets, and backgrounds once at startup via `AssetManager.preload_all()`.
* **Rationale:** Eliminates disk I/O stutters during gameplay and level transitions, while keeping asset paths and scaling logic centralized.

### 2.3 Immutable Configuration & Dependency Injection (`GameConfig`)
* **Choice:** Store parsed settings in frozen dataclasses (`@dataclass(frozen=True)` for `GameConfig` and `LevelConfig`) and inject `cfg` from `__main__.py` → `App` → `ScreenManager` → `Screen` / `Level`.
* **Rationale:** Immutability prevents accidental runtime mutations of game rules. Dependency injection avoids global mutable state and ensures every level and screen reads from a single validated source of truth.

### 2.4 Fault-Tolerant JSON Parser
* **Choice:** Custom character-by-character comment stripper (`Parser._strip_comments`) supporting `#`, `//`, and `/* */` while preserving quoted strings, followed by type checking, range clamping, odd-dimension enforcement, and automatic padding to at least 10 levels.
* **Rationale:** Guarantees zero tracebacks on malformed or incomplete user configurations, logging clear warnings and falling back to safe defaults as required by the specification.

### 2.5 External Maze Generator Integration (`A-Maze-ing`)
* **Choice:** Use the assigned `MazeGenerator` package unmodified with `perfect=False`. Level 1 uses the fixed `seed` from `config.json`, while subsequent levels omit `seed` to generate random mazes.
* **Rationale:** Adapts our loader to the external package's `size=(width, height)` tuple interface without altering third-party code, ensuring compatibility when the package is reinstalled during peer review.

### 2.6 Persistent Highscore System
* **Choice:** JSON file storage validated with `Pydantic` (`Highscore` model), enforcing a 10-character alphanumeric/space name limit and keeping only the Top 10 scores sorted descending.
* **Rationale:** Human-readable, lightweight, resilient to missing/corrupted files, and dynamically bound to `cfg.highscore_filename`.

### 2.7 Ghost Creation & Pathfinding Evolution
* **Choice:** `GhostFactory` registry pattern for instantiating the four ghost personalities in maze corners; evolved ghost navigation from basic movement to **FloodFill** (returning to respawn when eaten) and **BFS** (shortest-path chasing for Blinky, with a template for other personalities).
* **Rationale:** Decouples ghost instantiation from `Level` and provides deterministic, responsive arcade-style AI without getting stuck in corridors.

---

## 3. Risk Analysis & Mitigation

| Risk | Probability | Impact | Mitigation Strategy & Actual Outcome |
| :--- | :---: | :---: | :--- |
| **Corrupted or invalid `config.json` during defense** | High | High | Implemented strict extension checks, comment stripping, type validation, range clamping, odd-dimension adjustment, and fallback defaults in `Parser.load_config`. |
| **External `MazeGenerator` interface mismatch or failure** | Medium | High | Wrapped generator calls using its exact `(width, height)` tuple signature and `perfect=False`. Caught and fixed a `TypeError` during level transition where integers were passed instead of a tuple. |
| **Git merge conflicts across shared controllers** | High | Medium | Used dedicated branches (`blinky`, `inky`) with frequent synchronization merges and proactive team communication before large refactors (e.g., `GameConfig` integration). |
| **Window resizing breaking sprite proportions or HUD** | Medium | Medium | Implemented dynamic `on_resize` propagation through `ScreenManager` and standardized sprite aspect ratios (e.g., fixing distorted Pinky sprite and menu selector scaling). |
| **Unhandled exceptions or `mypy` / `flake8` failures** | Medium | High | Configured `pyproject.toml` and `Makefile` `lint` targets early (Nov 17) and ran static checks continuously throughout development. |
| **Ghost state edge cases (`Frozen`, `FRIGHTENED`, `EATEN`)** | Medium | Medium | Isolated state transitions in `Ghost` and `GameScreen._update_ghosts`, resolving frozen-state bugs and refining visual collision distance (`_HIT_DISTANCE = 0.5`). |

---

## 4. Team Organization & Workflow

### 4.1 Roles & Responsibilities

| Member (42 Login) | Git Branch | Primary Responsibilities |
| :--- | :--- | :--- |
| **`jcamarer`** (`janmazon`) | `blinky` | Visual assets & volcano theme, `AssetManager` preloading, HUD & `Ready`/`Level Complete` overlays, `InstructionsScreen`, `Highscores` persistence & `Parser`, `GameConfig`/`LevelConfig` & fault-tolerant JSON validation, pellet consumption & level progression, `mypy --strict` configuration. |
| **`aeiros-t`** (`Ander4`) | `inky` | MVC architecture & `ScreenManager`, `GhostFactory`, dynamic window/maze resizing, `MainMenuScreen`, `PauseScreen`, `FinishGameScreen` base, smooth Pac-Man movement & `Directions` refactor, ghost collisions & life loss, cheat mode system, ghost states (`FRIGHTENED`, `EDIBLE`, `Frozen`), `FloodFill` respawn & `BFS` pathfinding. |

### 4.2 Communication & Decision Making
* **Synchronization:** Daily coordination via messaging and in-person campus sessions to agree on interfaces (e.g., `Level` getters/setters, `GameConfig` fields, and `ScreenManager` properties) before merging.
* **Git Strategy:** Each developer worked on their own long-lived branch (`blinky` and `inky`) and merged the other's branch regularly to keep divergence small.

### 4.3 Blocking Points & Conflicts Resolved
1. **Merge Conflicts on Core Controllers (Nov 24 & Dec 10):** Simultaneous edits to `game_screen.py`, `main_menu_screen.py`, and `level.py` (first during Pac-Man movement + HUD clock integration, and later when removing hardcoded values for `GameConfig`) caused merge conflicts. Resolved by reviewing diffs together and dedicating explicit merge-resolution commits.
2. **Hardcoded Values Scattered Across Layers:** Early prototypes hardcoded lives (`3`), frightened duration (`15.0`), and highscore paths. Resolved by refactoring `Level.__init__` and screens to accept `GameConfig` via `ScreenManager.cfg`.
3. **Pause Key Conflict (`ESC` vs. `SPACE`):** Using `ESC` for both pausing and exiting sub-screens caused navigation friction; standardized `SPACE` for toggling pause and `ESC` for closing overlays (`Instructions`, `Highscores`).
4. **Ghost `Frozen` State Bugs:** Freezing ghosts while in `FRIGHTENED` or `EATEN` states caused inconsistent behavior; refactored `isFrozen()` checks in `GameScreen._update_ghosts` to decouple freezing from AI status.

---

## 5. Acceptance Test Plan & Bug Log

### 5.1 Acceptance Test Matrix

| ID | Feature / Requirement | Test Case | Expected Result | Status |
| :--- | :--- | :--- | :--- | :---: |
| **AT-01** | **Config Parsing** | Launch with valid `config.json` containing `#`, `//`, and `/* */` comments. | Game loads all values cleanly with no errors. | Pass |
| **AT-02** | **Faulty Config Handling** | Pass even dimensions (`width: 20`), out-of-range `lives: 99`, missing keys, and `< 10` levels. | Warnings logged; values clamped/adjusted to odd; levels padded to 10; no crash. | Pass |
| **AT-03** | **Invalid Config File** | Pass a non-`.json` file or broken JSON syntax. | Clear error message printed; clean exit with no Python traceback. | Pass |
| **AT-04** | **Maze Seeding** | Start Level 1 twice; advance to Level 2 twice. | Level 1 layout is identical (`cfg.seed`); Level 2+ layouts are randomly generated. | Pass |
| **AT-05** | **Player Movement & Pellets** | Move with Arrow keys / WASD; eat normal pellets and corner super-pellets. | Smooth corridor movement; score increases by configured points; super-pellets trigger `FRIGHTENED`. | Pass |
| **AT-06** | **Ghost AI & Collisions** | Collide with chasing ghost, edible ghost, and observe eaten ghost respawn. | Chasing ghost removes 1 life & respawns Pac-Man; edible ghost awards points & returns home via `FloodFill`. | Pass |
| **AT-07** | **Cheat Mode** | Press `L` (skip), `U` (lives), `F` (freeze), `I` (invincibility), `P` (speed), `O` (game over). | Each cheat toggles/executes immediately to facilitate peer review. | Pass |
| **AT-08** | **Highscore Persistence** | Finish game (win/lose), enter valid name (≤10 chars), restart game, open Highscores. | Score saved to `cfg.highscore_filename`, sorted in Top 10, and displayed on reload. | Pass |
| **AT-09** | **UI & Window Resizing** | Resize window across Main Menu, Game, Pause, Instructions, and Finish screens. | All layouts, HUD, and maze scale dynamically without distortion. | Pass |
| **AT-10** | **Code Quality** | Run `make lint` (`flake8` + `mypy`). | Zero style or static type errors. | Pending Final Check |

### 5.2 Key Bugs Found & Fixed

| Bug Description | Root Cause | Fix Applied |
| :--- | :--- | :--- |
| Inverted/offset maze cell lookups | Swapped `(x, y)` indexing in `Maze.getCell`. | Corrected coordinate order in `maze.py` (Nov 13). |
| Distorted Pinky sprite & unscaled menu selector | Non-uniform asset dimensions and fixed pixel sizing. | Standardized sprite dimensions and tied selector size to window resize (Nov 26 & Dec 4). |
| `TypeError` when advancing to Level 2 | `MazeGenerator` called with `(width, height)` as two `int` args instead of `size=(width, height)` tuple. | Updated `GameScreen._advance_level` to pass `size=(level_cfg.width, level_cfg.height)` (Dec 10). |
| `cfg.lives` ignored on game start | `Level._initialize_pacman()` called without passing `cfg.lives`. | Updated `Level.__init__` to call `self._initialize_pacman(cfg.lives)` (Dec 10). |
| Highscores always saved to default path | `FinishGameScreen._confirm` omitted `path` argument in `Parser.save_highscores`. | Passed `self._manager.cfg.highscore_filename` when saving (Dec 10). |