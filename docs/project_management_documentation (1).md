# Project Management Documentation — Pac-Man

## 1. Team Organization

This project was developed collaboratively by two 42 Urduliz students:

* **jcamarer (`janmazon`)**
  * **Primary responsibilities**: Root entry point (`pac-man.py`), JSON configuration parser with comment stripping and clamping (`Parser`, `GameConfig`, `LevelConfig`), highscore persistence and Pydantic validation (`Highscore`), centralized asset loading (`AssetManager`), visual assets and UI views (`MainMenuView`, `GameView`, `PauseView`, `HighscoresView`, `InstructionsView`, `FinishGameView`), HUD and banners (`READY`, `LEVEL_COMPLETE`, `VICTORY`, `DEFEAT`), encapsulation fixes, naming cleanup, and build/lint tooling (`Makefile`, `pyproject.toml`).

* **aeiros-t (`Ander Eiros Tejedor`)**
  * **Primary responsibilities**: Initial repository and maze rendering prototype, MVC-style screen stack architecture (`App`, `Screen`, `ScreenManager`, `MainMenuScreen`, `GameScreen`, `PauseScreen`, `HighscoresScreen`, `InstructionsScreen`, `FinishGameScreen`), `GhostFactory`, `Directions` module, smooth `PacMan` movement and collision mechanics, cheat system, and Ghost AI (BFS/flood-fill distance maps, `FRIGHTENED` fleeing, `EATEN` return-to-respawn, `Frozen` state, `Blinky`, `Pinky`, and `Clyde` behaviors).

### Workflow & Decision Making

* **Version Control**: Git with two active development branches (`blinky` used by `janmazon`, `inky` used by `aeiros-t`), periodically merged to integrate features.
* **Coordination**: Architectural changes (such as splitting views from controllers, centralizing `AssetManager`, and introducing `GameConfig`) were agreed upon before refactoring, and integration conflicts were resolved manually during branch merges.
* **Quality Assurance**: Static analysis enforced via `Makefile` targets (`make lint` and `make lint-strict`) running `flake8` and `mypy --strict`.

## 2. Project Timeline, Gantt Chart & Progress Tracking

Development spanned **November 13, 2026 to December 14, 2026**, organized into four milestones:

### Gantt Chart

```mermaid
gantt
    title Pac-Man Project Timeline (Nov 13 – Dec 14, 2026)
    dateFormat YYYY-MM-DD
    axisFormat %b %d

    section Phase 1: Setup & Core Rendering
    Repo setup, Makefile & mazegenerator wheel     :done, p1_1, 2026-11-13, 2026-11-14
    Core models (Cell, Maze, Level, PacMan, Ghost) :done, p1_2, 2026-11-13, 2026-11-17
    Initial Pygame maze, pellets & sprites         :done, p1_3, 2026-11-13, 2026-11-19

    section Phase 2: Architecture & UI
    GhostFactory & MVC screen stack refactor       :done, p2_1, 2026-11-20, 2026-11-21
    Volcano assets & AssetManager centralization   :done, p2_2, 2026-11-20, 2026-11-24
    Pause, Highscores & HUD / Banners UI           :done, p2_3, 2026-11-23, 2026-11-27
    Smooth Pac-Man movement, lives & Cheats        :done, p2_4, 2026-11-25, 2026-11-27

    section Phase 3: Ghost AI & Config Parser
    Frightened / Eaten / Frozen ghost states       :done, p3_1, 2026-12-02, 2026-12-05
    Instructions, Victory/Defeat & Highscore save  :done, p3_2, 2026-12-04, 2026-12-05
    Flood-fill / BFS pathfinding & Blinky AI       :done, p3_3, 2026-12-09, 2026-12-11
    Comment-aware JSON Parser & GameConfig         :done, p3_4, 2026-12-09, 2026-12-10

    section Phase 4: Stabilization & Delivery
    pac-man.py CLI, Pinky & Clyde AI, bug fixes    :done, p4_1, 2026-12-14, 2026-12-15
    Encapsulation, naming & mypy --strict pass     :done, p4_2, 2026-12-14, 2026-12-15
    Print cleanup, PEP 257 docstrings & README     :active, p4_3, 2026-12-14, 2026-12-16
    Packaging & public platform release            :p4_4, 2026-12-15, 2026-12-17
```

### Actual Progress vs. Planned Milestones

| Phase | Dates | Planned Focus | Actual Progress (from Git History) | Status |
| ----- | ----- | ------------- | ---------------------------------- | ------ |
| **Phase 1: Setup & Core Rendering** | Nov 13 – Nov 19 | Repo setup, `mazegenerator` integration, basic models and Pygame rendering | Created `Makefile`, `pyproject.toml`, `uv.lock`, `Cell`, `Maze`, `Level`, `PacMan`, `Ghost`; rendered maze, pellets, 42 block, and initial sprites; configured `mypy` overrides. | Completed |
| **Phase 2: Architecture & UI/Screens** | Nov 20 – Nov 27 | MVC separation, screens, assets, HUD, movement, highscores, cheats | Built `GhostFactory`, `ScreenManager`, and all screens/views; created volcano-themed assets and `AssetManager`; implemented smooth Pac-Man movement, pellet eating, lives, HUD, `READY` / `LEVEL_COMPLETE` banners, cheats, and `Highscores` screen. | Completed |
| **Phase 3: Ghost AI & Config Parser** | Dec 2 – Dec 11 | Ghost states, pathfinding, JSON config parser, highscore persistence | Implemented `FRIGHTENED` / `EATEN` / `Frozen` states, flood-fill/BFS distance maps, `Blinky` chase, `InstructionsScreen`, victory/defeat screens, highscore saving, and full comment-aware JSON `Parser`. | Completed |
| **Phase 4: Stabilization & Delivery** | Dec 14 – Submission | Root entry point, ghost personalities, encapsulation, docs, packaging | Added `pac-man.py`, `Pinky` & `Clyde` AI, ghost respawn on hit, `EATEN` super-pellet fix, speed cheat toggle, encapsulation & naming cleanup, `mypy --strict` / `flake8` compliance. Remaining: `Inky` tuning, debug `print()` cleanup, PEP 257 docstrings, `README.md`, packaging & platform upload. | In Progress |

## 3. Project Analysis & Technical Choices

* **Modular MVC-like Architecture**: Separated domain logic (`src/models`), rendering (`src/view`), screen/event orchestration (`src/controller`), object creation (`src/factories`), and I/O utilities (`src/utils`) so views remain decoupled from game rules and screens can be stacked (e.g., `PauseScreen` over `GameScreen`).
* **External Maze Generator Integration**: Integrated the assigned `mazegenerator-2.1.0` wheel via `uv` without modifying its source code, adapting `Maze` and `Cell` to decode its bitmask wall format and `15`-value `"42"` cells.
* **Centralized Asset Management**: Introduced `AssetManager` (`ImageAsset`, `SheetAsset`) with `preload_all()` at startup and dynamic rescaling on `VIDEORESIZE` events so all screens scale cleanly to any window size.
* **Configuration & Validation**: Used frozen dataclasses (`GameConfig`, `LevelConfig`) parsed by a custom comment-stripping JSON `Parser` that clamps out-of-range values and falls back to safe defaults without tracebacks. Used `pydantic` (`Highscore`) to validate names (max 10 chars, alphanumeric and spaces) and non-negative scores.
* **Pathfinding**: Used BFS distance maps (`Maze.calculate_distance_map`) cached per respawn corner (`_distance_maps`) for `EATEN` ghosts and recalculated on target change for `CHASE` mode.

## 4. Risk Analysis & Mitigation

| Risk | Impact | Mitigation Applied |
| ---- | ------ | ------------------ |
| **Faulty or hand-edited `config.json` / `highscores.json`** | Crash or Python traceback during evaluation | Implemented comment stripping (`#`, `//`, `/* */`), type checks, range clamping with warnings, and `pydantic` validation with safe fallback defaults. |
| **External `mazegenerator` failures** | Unhandled exception when starting or advancing levels | Wrapped `MazeGenerator` calls in `try/except` blocks with clear error messages and clean exit. |
| **Parallel development merge conflicts** | Broken imports or overwritten logic between `blinky` and `inky` | Separated responsibilities by layer (views/utils vs. gameplay/AI) and performed frequent merges to resolve conflicts early. |
| **NFS temporary lock files (`.nfs*`)** | Polluting the Git repository with system artifacts | Identified locking processes via `lsof .nfs*`, closed them, removed tracked `.nfs` files with `git rm`, and avoided blind `git add .`. |
| **Packaging asset path issues** | Packaged executable failing to locate `assets/` or `config.json` | Planned relative/bundle-safe path resolution in `AssetManager` and testing the standalone build before final upload. |

## 5. Acceptance Test Plan

### Verified Features & Fixes

* **CLI & Configuration**: Verified single-argument enforcement in `pac-man.py`, `.json` extension check, comment parsing, and default clamping.
* **Maze & Level Progression**: Verified fixed-seed first level (`seed`), random subsequent levels, 10-level progression, score/lives preservation across levels, and `READY` / `LEVEL_COMPLETE` transitions.
* **Player & Collisions**: Verified 4-direction smooth movement (WASD + Arrows), wall collision, pellet/super-pellet consumption, life loss, respawn, and game-over/victory flow.
* **Ghost States & Bugs Fixed**:
  * *Bug*: Eating a super-pellet overwrote ghosts in `Status.EATEN` back to `Status.FRIGHTENED`. *Fix*: Guarded status transition in `Level.consume_pellet()`.
  * *Bug*: Ghosts remained on Pac-Man's position after a hit, causing instant repeated deaths. *Fix*: Added `Ghost.teleport_to_respawn()` in `GameScreen._after_hit()`.
  * *Bug*: Speed cheat stacked indefinitely. *Fix*: Converted `PacMan.speed_cheat()` into a fixed-speed toggle.
  * *Bug*: `HighscoresView` failed to fill empty slots when fewer than 10 scores existed. *Fix*: Added default placeholder rows.
* **Static Analysis**: Verified `make lint` and `make lint-strict` (`flake8` + `mypy --strict`) pass with 0 errors across all 33 source files.

### Pending Verification Before Final Submission

* End-to-end test after removing debug `print()` statements and completing PEP 257 docstrings.
* Full test of the packaged build on a clean environment and verification of the public platform (Itch.io / Steam) unlisted link.

## 6. Blocking Points & Conflicts Summary

* **Architectural Refactoring Merges**: Moving from a single `src/view/pygame.py` file to separate `controller/` and `view/` packages, and later integrating `GameConfig` across 10 files, produced significant merge conflicts between `blinky` and `inky` that required manual resolution.
* **NFS Lock File Incident**: Deleting `src/__main__.py` and moving files on 42's NFS filesystem while a desktop portal process (`xdg-document-portal`) held a handle created a `.nfs000...` artifact that was briefly committed and then cleanly removed.
* **Strict Type-Checking (`mypy --strict`)**: Encountered implicit re-export errors in `src/utils/__init__.py` and missing return annotations on `__init__` methods; resolved by importing models directly from `src.models` and adding explicit annotations.




# Decisiones tecnicas

Las decisiones técnicas principales que definen la arquitectura y funcionamiento del proyecto son:

- Arquitectura MVC con pila de pantallas (ScreenManager): se separó la lógica de dominio (src/models), el renderizado (src/view), el control de flujo y eventos (src/controller), la creación de entidades (src/factories) y las utilidades de E/S (src/utils). Gestionar las pantallas como una pila (push, pop, switch) permite abrir superposiciones como PauseScreen o InstructionsScreen sin destruir el estado de la partida en GameScreen, y propagar eventos de redimensionado (VIDEORESIZE) a todas las capas activas

- Precarga centralizada de recursos y escalado dinámico (AssetManager + Pygame): todas las imágenes y hojas de sprites se cargan y dividen una sola vez al arrancar (preload_all()), evitando tirones por lectura de disco durante la partida. Las vistas reescalan fuentes, laberinto y HUD dinámicamente al cambiar el tamaño de ventana. Además, _resolve_path() detecta si el juego corre desde código fuente o empaquetado (sys._MEIPASS) para localizar los assets sin fallos.

- Configuración inmutable con inyección de dependencias (GameConfig): las opciones de partida se guardan en dataclass(frozen=True) (GameConfig y LevelConfig) y se inyectan de arriba abajo (pac-man.py → App → ScreenManager → pantallas y Level). Así se evita estado global mutable y se garantiza que todas las capas lean los mismos parámetros validados.

- Parser JSON tolerante a fallos con soporte de comentarios (Parser): se implementó un eliminador de comentarios carácter a carácter (_strip_comments) que soporta #, // y /* */ sin romper cadenas entrecomilladas. Sobre el JSON limpio se validan tipos, se ajustan valores fuera de rango (clamping), se fuerzan dimensiones impares de laberinto y se garantiza un mínimo de 10 niveles, registrando avisos claros en lugar de lanzar tracebacks.

- Integración desacoplada del paquete externo mazegenerator: se consume mazegenerator-2.1.0 tal cual, sin modificarlo, con perfect=False para evitar callejones sin salida. El adaptador recae en Maze y Cell, que decodifican la máscara de bits de paredes y el bloque central 42 (valor 15). El nivel 1 usa la semilla fija de config.json y los niveles siguientes se generan aleatoriamente, con llamadas protegidas por try/except.

- IA de fantasmas con GhostFactory, máquina de estados y BFS: el patrón Factory (GhostFactory) desacopla la creación de las cuatro personalidades en las esquinas. Cada fantasma gestiona estados independientes (START, CHASE, FRIGHTENED, EATEN, más el estado de congelación del modo cheat) y navega con mapas de distancias por BFS (Maze.calculate_distance_map). Los mapas de retorno a las esquinas se precalculan y cachean al iniciar el nivel para el estado EATEN, mientras que los mapas de persecución solo se recalculan cuando cambia la casilla objetivo. El movimiento interpolado (get_visual_coords) y la colisión por distancia euclidiana (_HIT_DISTANCE = 0.5) suavizan la jugabilidad frente a una cuadrícula discreta.

- Persistencia de récords en JSON validado con Pydantic (Highscore): en lugar de añadir una base de datos, se optó por un JSON local legible y ligero, validado con un modelo de Pydantic que impone nombres de hasta 10 caracteres alfanuméricos o espacios, puntuaciones no negativas, ordenación descendente y recorte automático al Top 10. El sistema tolera archivos ausentes o corruptos y resuelve rutas relativas respecto a la carpeta del ejecutable o del proyecto (_resolve_highscore_path).

- Entorno reproducible, tipado estricto y empaquetado autónomo: se usa uv (pyproject.toml y uv.lock) junto con un Makefile para automatizar instalación, ejecución, depuración y análisis estático (flake8 y mypy --strict con el plugin de Pydantic). Para la distribución en Itch.io se eligió PyInstaller en modo carpeta (--onedir mediante pac-man.spec y package.sh), manteniendo config.json e INSTRUCTIONS.txt accesibles y editables junto al binario y permitiendo arrancar sin argumentos cuando sys.frozen está activo.   