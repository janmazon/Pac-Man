## Gantt Chart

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
    Repository setup                    :p1_1, 2026-11-09, 3d
    Task allocation                     :p1_2, 2026-11-09, 7d
    Timeline definition                 :p1_3, 2026-11-09, 7d

    section Sprint 2: Maze & Assets
    Mazegenerator integration           :p2_1, 2026-11-16, 3d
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
    Core gameplay loop                  :p4_2, 2026-12-04, 10d
    4 ghost AI personalities            :p4_3, 2026-11-30, 5d
    Ghost states & pathfinding          :p4_4, 2026-12-04, 10d
    Cheat Mode completion               :p4_5, 2026-11-30, 5d

    section Sprint 5: Polish & Release
    Polish & edge-case handling         :p5_1, 2026-12-14, 3d
    Code documentation                  :p5_2, 2026-12-14, 7d
    PyInstaller & itch.io build         :p5_3, 2026-12-14, 1d
    Screenshots & project docs          :p5_4, 2026-12-14, 7d
```