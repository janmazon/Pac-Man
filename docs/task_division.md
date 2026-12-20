# Team Organization & Task Distribution

Development was carried out in parallel across two dedicated feature branches—`inky` (`aeiros-t`) and `blinky` (`jcamarer`)—with frequent merges to keep both workstreams aligned and minimize integration conflicts.

## Responsibilities by Member

Given aeiros-t's technical background and expertise, he was primarily responsible for the project structure, core mechanics, and ghost AI implementation. Meanwhile, jcamarer, whose main interests lie in visual design and graphics, was primarily responsible for creating and integrating the visual assets, developing the HUD elements, implementing the parser, and handling packaging and documentation. Below is a detailed breakdown of each member's tasks:

### `aeiros-t` (Branch: `inky`)
- **Project Bootstrap & Core Setup:** Initial repository structure (`Makefile`, `pyproject.toml`, `uv.lock`, `.gitignore`), integration of the external `mazegenerator-2.1.0` package, initial maze rendering (including the central `42` pattern), dynamic window resizing, and initial implementations of `Cell`, `Maze`, `Level`, `PacMan`, and `Ghost`.
- **MVC Architecture & Screen Management:** Refactored the initial monolithic `pygame.py` prototype into decoupled `controller/` and `view/` layers, implementing `App`, `Screen`, `ScreenManager`, `GameScreen`, `GameView`, and `GhostFactory`.
- **Core UI Screens:** Built the base structure and logic for `MainMenuScreen`/`MainMenuView`, `PauseScreen`/`PauseView` (including the Pac-Man menu selector), `HighscoresScreen`/`HighscoresView` (with the initial `Highscore` model), and `FinishGameScreen`/`FinishGameView`.
- **Pac-Man Mechanics & Cheat Mode:** Extracted `Directions`, implemented smooth interpolated movement and directional sprite rendering, ghost collision handling (life loss and respawn reset), and the evaluation Cheat Mode framework.
- **Ghost AI & Pathfinding:** Implemented ghost states (`FRIGHTENED`, `EDIBLE`, and freeze mode), BFS/Flood-Fill distance maps in `maze.py` for chasing and respawning, and all four distinct ghost personalities (**Blinky**, **Clyde**, **Pinky**, and **Inky**).

### `jcamarer` (Branch: `blinky`)
- **Visual Assets & Resource Management:** Created, refined, and maintained all sprites, backgrounds, titles, and UI graphics in `assets/`; designed and centralized `AssetManager` with startup preloading.
- **HUD, Visual Polish & Instructions Screen:** Built the framed HUD (lives, score, timer), gameplay overlays (`Ready`, `Level Complete`, `Victory`/`Defeat`), two-column highscores layout, scalable main menu selector, and the complete `InstructionsScreen`/`InstructionsView`.
- **Gameplay Flow & Scoring Rules:** Implemented pellet/super-pellet placement and consumption, level progression, movement-triggered level timer, escalating combo multipliers for consecutive ghosts eaten, speed balancing, and edge-case fixes (last life `0`, ghost resets on hit, protecting `EATEN` ghosts from super-pellets).
- **Configuration, Parser & Persistence:** Implemented `GameConfig` and the custom JSON `Parser` with comment support (`#`, `//`, `/* */`) with type/range validation, `NaN`/`Infinity` protection, Top 10 highscore persistence (alphanumeric and 10-character validation), and migration to the `pac-man.py` entry point.
- **Code Quality, Packaging & Documentation:** Enforced `mypy --strict` and `flake8` compliance, refactored naming (`snake_case`) and encapsulation, wrote docstrings across all modules, adapted asset/highscore/CLI path resolution for packaged builds (`sys._MEIPASS`), set up PyInstaller packaging for Itch.io (`pac-man.spec`, `package.sh`, `INSTRUCTIONS.txt`), captured screenshots, and drafted `README.md`.

---

## Responsibility Matrix

| Area / Module | Primary Owner | Collaboration / Support |
| :--- | :--- | :--- |
| **Initial Setup & `mazegenerator` Integration** | `aeiros-t` | `jcamarer` (`Makefile`, `pyproject.toml`, `pac-man.py` adjustments) |
| **MVC Architecture, `ScreenManager` & `GhostFactory`** | `aeiros-t` | `jcamarer` (`GameConfig` injection, encapsulation) |
| **Screens & Menus (`Main`, `Pause`, `Highscores`, `Finish`)** | `aeiros-t` (core structure & logic) | `jcamarer` (visual polish, Victory/Defeat states, `Instructions`) |
| **Graphics, Assets, HUD & `AssetManager`** | `jcamarer` | `aeiros-t` (initial maze scaling, pause selector) |
| **Pac-Man Movement, Collisions & Cheat Mode** | `aeiros-t` | `jcamarer` (pellet consumption, level transitions, terminal feedback) |
| **Ghost AI (BFS & 4 Personalities)** | `aeiros-t` | `jcamarer` (base movement logic, combo scoring, speed tuning, edge cases) |
| **JSON Configuration (`Parser`, `GameConfig`) & Highscore Persistence** | `jcamarer` | `aeiros-t` (initial `Highscore` model & view defaults) |
| **Code Quality (`mypy`/`flake8`, Docstrings)** | `jcamarer` | `aeiros-t` (cleanup and adjustments across models/controllers) |
| **Itch.io Packaging (`PyInstaller`) & Documentation (`README`, `docs`)** | `jcamarer` | `aeiros-t` (review and integration) |

---

## Development Timeline

| Phase | Dates | Key Milestones |
| :--- | :--- | :--- |
| **1. Foundation & Prototype** | Nov 9 – Nov 15 | Repository setup, `mazegenerator` integration, maze rendering and dynamic resizing, initial domain models, and first visual assets. |
| **2. MVC Architecture & Screens** | Nov 16 – Nov 22 | Separation of `controller`/`view`, `ScreenManager`, `GhostFactory`, Main Menu/Pause/Highscores screens, revamped visual assets, HUD frame, and `AssetManager`. |
| **3. Core Gameplay Loop** | Nov 23 – Nov 29 | Smooth Pac-Man movement, pellets and level progression, `Ready`/`Level Complete` phases, collisions, Cheat Mode, Finish Game & Instructions screens, and highscore persistence. |
| **4. Ghost AI & Configuration** | Nov 30 – Dec 13 | `FRIGHTENED`/`EATEN` states, Flood-Fill/BFS pathfinding, Blinky/Clyde/Pinky AI, comment-enabled `Parser` and `GameConfig`, `pac-man.py` entry point, `mypy --strict` and `flake8` compliance. |
| **5. Polish, Packaging & Final AI** | Dec 14 – Dec 20 | Full codebase docstrings, edge-case fixes, packaged path resolution (`sys._MEIPASS`), PyInstaller build (`pac-man.spec`/`package.sh`), screenshots, `README.md`, and final Inky AI implementation. |