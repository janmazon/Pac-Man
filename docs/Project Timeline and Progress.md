# Project Timeline & Progress

## Initial Project Plan

From the beginning, our objective was to have the project complete and ready for submission by **21 December 2026**. To achieve this, we decided to plan the project using the **agile** methodology. The period from **9 November 2026** to **20 December 2026** spans six weeks. We planned a five-sprint structure, with each sprint lasting one week, except for the fourth sprint, which would last two weeks (as explained below).

During the first sprint, our main objectives were to define the task allocation, establish the project timeline, and lay the foundations for the project.

During the second sprint, one of our objectives was to understand how the external `mazegenerator` module worked and how to integrate it into our project. Another objective was to define the visual style of the game assets and create them.

During the third sprint, our objective was to have all game screens fully functional and interconnected, establishing the core game flow: **Main Menu > Start Game > Win or Lose > Enter Name for Highscores > Back to Main Menu**.

The fourth sprint was planned to last two weeks due to personal commitments and public holidays. Its main objectives were to implement the core gameplay loop and develop the AI for all four ghosts.

During the fifth and final sprint, our objectives were to polish the game, prepare the distribution package for itch.io, and complete the project documentation.

Here is the planned project timeline:

| Phase | Dates | Key Milestones |
| :--- | :--- | :--- |
| **1. Task Allocation & Project Foundation** | Nov 9 – Nov 15 | Repository setup, task allocation, and project timeline definition. |
| **2. Mazegenerator Integration & Visual Design** | Nov 16 – Nov 22 | Maze rendering in the `Game` screen, creation of all game assets, and integration and rendering of Pac-Man, ghost, and pellet sprites in the `Game` screen. |
| **3. Game Screens & Core Flow** | Nov 23 – Nov 29 | Implementation and integration of the `MainMenu`, `Game`, `Pause`, `GameOver` and `Highscores` screens. |
| **4. Core Gameplay Loop & Ghost AI** | Nov 30 – Dec 13 | Pac-Man movement and level progression, `Ready`/`Level Complete` phases, collision handling, Cheat Mode, Finish Game & Instructions screens, and highscore persistence. Implementation of `FRIGHTENED`/`EATEN` states, all four ghost personalities (Blinky, Clyde, Pinky, and Inky) and the comment-supporting JSON `Parser` and `GameConfig`. |
| **5. Final Polish, Packaging & Documentation** | Dec 14 – Dec 20 | Docstrings across the entire codebase, edge-case fixes, packaged path resolution (`sys._MEIPASS`), PyInstaller packaging (`pac-man.spec`/`package.sh`), screenshots, `README.md` and supporting documentation. |


# Otra version de la misma tabla

| Phase | Dates | Planned Milestones |
| :--- | :--- | :--- |
| **1. Task Allocation & Project Foundation** | Nov 9 – Nov 15 | Repository setup, task allocation, and project timeline definition. |
| **2. Mazegenerator Integration & Visual Design** | Nov 16 – Nov 22 | Integration of the external `mazegenerator`, initial maze rendering, creation of all game assets, and rendering of Pac-Man, ghost, and pellet sprites within the gameplay screen. |
| **3. Game Screens & Core Flow** | Nov 23 – Nov 29 | Implementation of the main menu, gameplay, pause, game over, and highscore screens, ensuring that all screens were interconnected. |
| **4. Core Gameplay Loop & Ghost AI** | Nov 30 – Dec 13 | Implementation of Pac-Man movement, level progression, collision handling, and the core gameplay loop. Development of all four ghost AI personalities, along with the different ghost states and pathfinding mechanics. |
| **5. Final Polish, Packaging & Documentation** | Dec 14 – Dec 20 | Final gameplay polishing, edge-case handling, code documentation, preparation of the PyInstaller distribution package for itch.io, screenshots, and project documentation. |


## Actual Development

Although this initial plan provided a roadmap for the development process, the actual development process did not follow it exactly. As development progressed, some tasks were rearranged, new requirements emerged, and certain features took more or less time than initially expected. The following section describes how the project actually evolved, highlighting the main development milestones and the differences between the initial plan and the final implementation.

### 1. Sprint 1 – Task Allocation & Project Foundation
 - What was actually implemented? Qué funcionalidades se desarrollaron realmente.
 - What changed from the initial plan? Qué se adelantó, retrasó o modificó.
 - Were there any relevant challenges? Qué dificultades o decisiones técnicas fueron importantes.

### 2. Sprint 2 – Maze Generator Integration & Visual Design

### 3. Sprint 3 – Game Screens & Core Flow

### 4. Sprint 4 – Core Gameplay & Ghost AI

### 5. Sprint 5 – Final Polish, Packaging & Documentation

### Development Summary