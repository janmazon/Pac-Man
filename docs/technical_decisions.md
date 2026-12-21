# Technical Decisions

The project was developed with a strong focus on software design, modularity, and performance. Several technical decisions were made to ensure a smooth gameplay experience while keeping the codebase easy to maintain and extend. This section outlines the main architectural choices and implementation strategies behind the game's architecture, engine, artificial intelligence, data persistence, and distribution.

## Architecture and Design

- **Pygame as the graphics library.** Pygame was chosen over MLX due to its cross-platform compatibility and the features required by the game, including event handling, window resizing, transparent surfaces, and frame rate control. It also simplifies packaging with PyInstaller.

- **MVC Architecture.** The code is organized into three layers: `models` contains the game logic and has no dependency on Pygame; `view` handles rendering; and `controller` manages user input and game states. This separation keeps the different components independent, making the code easier to maintain and modify.

- **Stack-based Screen Management.** `ScreenManager` manages screens through push, pop, and switch operations. This allows menus such as the pause screen or instructions to be displayed on top of the game without destroying its current state. It also centralizes updates, rendering, and window resize event handling.

- **External Maze Decoupling and `GhostFactory`.** `Maze` and `Cell` decode the external `mazegenerator` bitmask matrix once during level loading, isolating the rest of the codebase from the assigned package's internal representation. Meanwhile, `GhostFactory` centralizes the instantiation and corner placement of all four ghost personalities, decoupling level setup from concrete ghost subclasses.


## Game Engine and Artificial Intelligence

- **Delta-time Game Loop.** The game targets 60 FPS, but movement and timers are calculated using `dt`. This ensures consistent gameplay speed regardless of hardware performance. Additionally, a state machine (`READY`, `WAITING`, `PLAYING`, `HIT`, and `LEVEL_COMPLETE`) manages level initialization and transitions.

- **Grid-based Movement with Interpolation.** Movement decisions are made on a discrete grid to ensure that characters respect maze walls, while the view interpolates positions between tiles to provide smooth movement. Input buffering stores the next requested direction, allowing turns to be executed as soon as they become possible.

- **Ghost AI using BFS and Polymorphism.** Ghosts use BFS (Breadth-First Search) to calculate paths through the maze. Each ghost has a different chasing strategy, defining its target based on the player's position and the surrounding game state. When frightened, ghosts prioritize moving away from the player.

- **Rendering Optimization.** `AssetManager` preloads and caches images and sprite sheets. Additionally, walls and their lighting effects are rendered onto a reusable surface, which is only rebuilt when a level is created or the window is resized. This avoids unnecessary rendering operations on every frame.


## Persistence and Distribution

- **Fault-Tolerant Configuration Parser.** A custom JSON `Parser` strips `#`, `//`, and `/* */` comments while respecting string literals, then validates every key by clamping invalid or out-of-range values to safe defaults instead of crashing. The validated settings are stored in immutable `GameConfig` and `LevelConfig` structures defined with `@dataclass(frozen=True)`, preventing accidental runtime mutations.

- **Local Highscore Persistence.** Highscores are stored in JSON, providing a simple, portable, and easily inspectable solution. Pydantic validates the data through the `Highscore` model, checking rules such as name format and ensuring that scores are non-negative.

- **Packaging with PyInstaller.** The project uses PyInstaller's `--onedir` mode to reduce startup time and keep editable external files, such as configuration and highscore data, accessible. The project distinguishes between internal read-only assets and external files: internal assets are located using `sys._MEIPASS` in packaged builds, while external files are resolved relative to the executable. This allows the same codebase to work both in development and in the packaged distribution.