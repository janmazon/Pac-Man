# Project Timeline & Progress

## Initial Project Plan

From the beginning, our objective was to have the project complete and ready for submission by **21 December 2026**. To achieve this, we decided to plan the project using the **agile** methodology. The period from **9 November 2026** to **20 December 2026** spans six weeks. We planned a five-sprint structure, with each sprint lasting one week, except for the fourth sprint, which would last two weeks (as explained below).

During the first sprint, our main objectives were to define the task allocation, establish the project timeline, and lay the foundations for the project.

During the second sprint, one of our objectives was to understand how the external `mazegenerator` module worked and how to integrate it into our project. Another objective was to define the visual style of the game assets and create them.

During the third sprint, our objective was to have all game screens fully functional and interconnected, establishing the core game flow: **Main Menu > Start Game > Win or Lose > Enter Name for Highscores > Back to Main Menu**.

The fourth sprint was planned to last two weeks due to personal commitments and public holidays. Its main objectives were to implement the core gameplay loop and develop the AI for all four ghosts.

During the fifth and final sprint, our objectives were to polish the game, prepare the distribution package for itch.io, and complete the project documentation.

Here is the planned project timeline:

| Phase | Dates | Planned Milestones |
| :--- | :--- | :--- |
| **1. Task Allocation & Project Foundation** | Nov 9 – Nov 15 | Repository setup, task allocation, and project timeline definition. |
| **2. Mazegenerator Integration & Visual Design** | Nov 16 – Nov 22 | Integration of the external `mazegenerator`, initial maze rendering, creation of all game assets, and rendering of Pac-Man, ghost, and pellet sprites within the gameplay screen. |
| **3. Game Screens & Core Flow** | Nov 23 – Nov 29 | Implementation of the main menu, gameplay, pause, game over, and highscore screens, ensuring that all screens were interconnected. Implementation of `Parser`. Initial groundwork for Cheat Mode. |
| **4. Core Gameplay Loop & Ghost AI** | Nov 30 – Dec 13 | Implementation of Pac-Man movement, level progression, collision handling, and the core gameplay loop. Development of all four ghost AI personalities, along with the different ghost states and pathfinding mechanics. Implementation of Cheat Mode. |
| **5. Final Polish, Packaging & Documentation** | Dec 14 – Dec 20 | Final gameplay polishing, edge-case handling, code documentation, preparation of the PyInstaller distribution package for itch.io, screenshots, and project documentation. |


## Actual Development

Although this initial plan provided a roadmap for the development process, the actual development process did not follow it exactly. As development progressed, some tasks were rearranged, new requirements emerged, and certain features took more or less time than initially expected. The following section describes how the project actually evolved, highlighting the main development milestones and the differences between the initial plan and the final implementation.

### 1. Sprint 1 – Task Allocation & Project Foundation

During Sprint 1, the integration of the external `mazegenerator` required less development effort than anticipated. This allowed us to start creating and implementing the first versions of some game assets, including Pac-Man, the ghosts, and the pellets, as well as rendering the generated maze within a Pygame window.

### 2. Sprint 2 – Maze Generator Integration & Visual Design

During Sprint 2, after considering the scope of the different screens and the potential complexity of managing them, we decided to restructure the project around the MVC architecture. This architectural change helped us separate the game's logic from its visual representation, making the codebase easier to maintain and allowing new screens and features to be implemented with less coupling between components.

As part of this restructuring, we also introduced a centralized `AssetManager` to handle asset loading during game initialization, avoiding repeated loading operations during gameplay and improving runtime performance.

Since all tasks related to the `mazegenerator` had already been completed during the previous sprint, these architectural changes did not put us significantly behind schedule.

### 3. Sprint 3 – Game Screens & Core Flow

Following the architectural changes introduced in the previous sprint, we implemented the different game screens within the new structure. This allowed us to dedicate more time to other gameplay mechanics, particularly Pac-Man's movement.

We implemented smoother Pac-Man movement, replacing the initial cell-by-cell movement with a more fluid system. We also implemented level progression, the collision detection system between Pac-Man and the ghosts, Cheat Mode, and the remaining Finish Game and Instructions screens.

To facilitate the implementation and testing of the collision system, we initially introduced simple movement patterns for each ghost. These would later be replaced with more advanced behaviours reflecting each ghost's individual personality.

### 4. Sprint 4 – Core Gameplay & Ghost AI

During this sprint, we implemented the `FRIGHTENED` and `EATEN` states for the ghosts. The implementation of the `Parser`, initially planned for Sprint 3, was also postponed to this sprint due to the amount of work required during the previous sprints.

This was also the sprint in which we began implementing the individual ghost AI behaviours. By the end of the sprint, Blinky, Clyde, and Pinky had been implemented, leaving Inky for the final sprint due to the additional complexity of its internal calculations.

### 5. Sprint 5 – Final Polish, Packaging & Documentation

The final sprint remained largely unchanged from the initial plan. The main deviation was Inky's implementation, which had originally been scheduled for Sprint 4 but was postponed to this final stage.

### Development Summary

| Phase | Dates | Key Milestones |
| :--- | :--- | :--- |
| **1. Foundation & Prototype** | Nov 9 – Nov 15 | Repository setup, `mazegenerator` integration, maze rendering and dynamic resizing, initial domain models, and first visual assets. |
| **2. MVC Architecture & Screens** | Nov 16 – Nov 22 | Separation of Model, View, and Controller components, `ScreenManager`, `GhostFactory`, Main Menu, Pause, and Highscores screens, revamped visual assets, HUD implementation, and `AssetManager`. |
| **3. Core Gameplay Loop** | Nov 23 – Nov 29 | Smooth Pac-Man movement, pellets and level progression, `Ready`/`Level Complete` phases, collisions, Cheat Mode, Finish Game & Instructions screens, and highscore persistence. |
| **4. Ghost AI & Configuration** | Nov 30 – Dec 13 | `FRIGHTENED`/`EATEN` states, BFS-based Flood-Fill pathfinding, Blinky/Clyde/Pinky AI, `Parser` with comment support and `GameConfig`, `pac-man.py` entry point, `mypy --strict` and `flake8` compliance. |
| **5. Polish, Packaging & Final AI** | Dec 14 – Dec 20 | Docstrings throughout the codebase, edge-case fixes, packaged path resolution (`sys._MEIPASS`), PyInstaller build (`pac-man.spec`/`package.sh`), screenshots, `README.md`, and Inky AI implementation. |


### Initial Planning vs. Actual Development

| Sprint | Initial Planning | Actual Development | Main Differences |
|:----------|:----------|:----------|:----------|
| **1. Task Allocation & Project Foundation** | Repository setup, task allocation, project timeline definition, and initial project foundations. | Repository setup, `mazegenerator` integration, maze rendering, and creation of the first game assets. | The maze generator integration was completed earlier than expected, allowing initial asset development to begin. |
| **2. Maze Generator Integration & Visual Design** | `mazegenerator` integration, initial maze rendering, creation of game assets, and initial sprite rendering. | MVC architecture restructuring, `AssetManager` implementation, screen management improvements, and further visual development. | Maze generator integration had already been completed in Sprint 1, allowing time for architectural improvements. |
| **3. Game Screens & Core Flow** | Implementation of all game screens, `Parser`, and the foundations for Cheat Mode. | Implementation of the game screens, smoother Pac-Man movement, level progression, collision detection, Cheat Mode, and initial ghost movement patterns. | Gameplay mechanics were introduced earlier than expected, while the `Parser` implementation was postponed to Sprint 4. |
| **4. Core Gameplay Loop & Ghost AI** | Implementation of the core gameplay loop, all four ghost AI personalities, ghost states, pathfinding, and Cheat Mode. | Implementation of `FRIGHTENED` and `EATEN` states, pathfinding, Blinky, Clyde, and Pinky AI, and the `Parser`. | Most ghost AI personalities were implemented as planned, but Inky was postponed to Sprint 5. |
| **5. Final Polish, Packaging & Documentation** | Final gameplay polishing, edge-case handling, code documentation, PyInstaller packaging, screenshots, and project documentation. | Final polishing, edge-case fixes, code documentation, PyInstaller packaging, screenshots, README documentation, and Inky AI implementation. | The main deviation was completing Inky's AI, originally planned for Sprint 4, during the final sprint. |



```mermaid
---
config:
  gantt:
    leftPadding: 300
---
gantt
    title Pac-Man Project Initial Plan (Nov 9 – Dec 20, 2026)
    dateFormat YYYY-MM-DD
    axisFormat %b %d
    todayMarker off

    section Phase 1: Task Allocation & Project Foundation
    Repository setup                                       :p1_1, 2026-11-09, 2026-11-15
    Task allocation                                        :p1_2, 2026-11-09, 2026-11-15
    Project timeline definition                            :p1_3, 2026-11-09, 2026-11-15

    section Phase 2: Mazegenerator Integration & Visual Design
    External mazegenerator integration                     :p2_1, 2026-11-16, 2026-11-22
    Initial maze rendering                                 :p2_2, 2026-11-16, 2026-11-22
    Creation of all game assets                            :p2_3, 2026-11-16, 2026-11-22
    Pac-Man, ghost & pellet sprites in gameplay screen     :p2_4, 2026-11-16, 2026-11-22

    section Phase 3: Game Screens & Core Flow
    Main menu, gameplay, pause, game over & highscore screens :p3_1, 2026-11-23, 2026-11-29
    Screen interconnection (core game flow)                :p3_2, 2026-11-23, 2026-11-29
    Parser implementation                                  :p3_3, 2026-11-23, 2026-11-29
    Cheat Mode groundwork                                  :p3_4, 2026-11-23, 2026-11-29

    section Phase 4: Core Gameplay Loop & Ghost AI
    Pac-Man movement, level progression & collisions       :p4_1, 2026-11-30, 2026-12-14
    Core gameplay loop                                     :p4_2, 2026-11-30, 2026-12-14
    AI for the four ghost personalities                    :p4_3, 2026-11-30, 2026-12-14
    Ghost states & pathfinding                             :p4_4, 2026-11-30, 2026-12-14
    Cheat Mode                                             :p4_5, 2026-11-30, 2026-12-14

    section Phase 5: Final Polish, Packaging & Documentation
    Final gameplay polishing & edge-case handling          :p5_1, 2026-12-14, 2026-12-20
    Code documentation                                     :p5_2, 2026-12-14, 2026-12-20
    PyInstaller package for itch.io                        :p5_3, 2026-12-14, 2026-12-20
    Screenshots & project documentation                    :p5_4, 2026-12-14, 2026-12-20
```

```mermaid
---
config:
  gantt:
    leftPadding: 175
---
gantt
    title Pac-Man Project Initial Plan (Nov 9 – Dec 20, 2026)
    dateFormat YYYY-MM-DD
    axisFormat %b %d
    tickInterval 1week
    weekday monday
    todayMarker off

    section Sprint 1: Foundation
    Repository setup                    :p1_1, 2026-11-09, 7d
    Task allocation                     :p1_2, 2026-11-09, 7d
    Timeline definition                 :p1_3, 2026-11-09, 7d

    section Sprint 2: Maze & Assets
    Mazegenerator integration           :p2_1, 2026-11-16, 7d
    Initial maze rendering              :p2_2, 2026-11-16, 7d
    Game assets creation                :p2_3, 2026-11-16, 7d
    Sprites in gameplay screen          :p2_4, 2026-11-16, 7d

    section Sprint 3: Screens & Flow
    Core screens implementation         :p3_1, 2026-11-23, 7d
    Screen navigation flow              :p3_2, 2026-11-23, 7d
    JSON Parser implementation          :p3_3, 2026-11-23, 7d
    Cheat Mode groundwork               :p3_4, 2026-11-23, 7d

    section Sprint 4: Gameplay & AI
    Movement, levels & collisions       :p4_1, 2026-11-30, 14d
    Core gameplay loop                  :p4_2, 2026-11-30, 14d
    4 ghost AI personalities            :p4_3, 2026-11-30, 14d
    Ghost states & pathfinding          :p4_4, 2026-11-30, 14d
    Cheat Mode completion               :p4_5, 2026-11-30, 14d

    section Sprint 5: Polish & Release
    Polish & edge-case handling         :p5_1, 2026-12-14, 7d
    Code documentation                  :p5_2, 2026-12-14, 7d
    PyInstaller & itch.io build         :p5_3, 2026-12-14, 7d
    Screenshots & project docs          :p5_4, 2026-12-14, 7d
```