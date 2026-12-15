from dataclasses import dataclass


@dataclass(frozen=True)
class LevelConfig:
    """Store the width and height of a single game level.

    Attributes:
        width: Number of columns in the maze.
        height: Number of rows in the maze.
    """

    width: int = 19
    height: int = 11


@dataclass(frozen=True)
class GameConfig:
    """Store all game settings and default values.

    Attributes:
        highscore_filename: Path to the JSON file storing highscores.
        lives: Starting number of player lives.
        points_pellet: Points earned for eating a normal pellet.
        points_superpellet: Points earned for eating a super pellet.
        points_ghost: Points earned for eating a frightened ghost.
        frightened_duration: Seconds ghosts stay frightened.
        level_max_time: Time limit per level in seconds.
        seed: Random seed used to generate the first level maze.
        levels: Tuple with size settings for each level.
    """

    highscore_filename: str = "data/highscores.json"
    lives: int = 3
    points_pellet: int = 10
    points_superpellet: int = 50
    points_ghost: int = 200
    frightened_duration: float = 10.0
    level_max_time: float = 300.0
    seed: int = 42
    levels: tuple[LevelConfig, ...] = (LevelConfig(),) * 10
