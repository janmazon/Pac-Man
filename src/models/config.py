from dataclasses import dataclass


@dataclass(frozen=True)
class LevelConfig:
    width: int = 19
    height: int = 11


@dataclass(frozen=True)
class GameConfig:
    highscore_filename: str = "data/highscores.json"
    lives: int = 3
    points_pellet: int = 10
    points_superpellet: int = 50
    points_ghost: int = 200
    frightened_duration: float = 10.0
    level_max_time: float = 300.0
    seed: int = 42
    levels: tuple[LevelConfig, ...] = (LevelConfig(),) * 10
