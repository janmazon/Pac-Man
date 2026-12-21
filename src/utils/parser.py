import json
import math
import sys
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from src.models import Highscore, GameConfig, LevelConfig


class Parser:
    """Handle loading and saving JSON config and highscore files."""

    @staticmethod
    def load_highscores(path: str = "data/highscores.json") -> list[Highscore]:
        """Load and validate the top 10 highscores from a JSON file.

        Args:
            path: Path to the highscores JSON file.

        Returns:
            List of up to 10 validated highscores sorted from highest
            to lowest.
        """

        resolved_path = Parser._resolve_highscore_path(path)
        data: list[dict[str, Any]] = []

        try:
            with open(resolved_path, encoding="UTF-8") as file:
                raw = json.load(file)
                if isinstance(raw, list):
                    data = raw

        except FileNotFoundError:
            return []

        except (json.JSONDecodeError, OSError) as e:
            print(f"Error loading {resolved_path}: {e}")
            return []

        highscores: list[Highscore] = []
        for item in data:
            try:
                highscores.append(Highscore.model_validate(item))
            except ValidationError as e:
                print(f"Validation error: {e}")

        highscores.sort(key=lambda h: h.score, reverse=True)

        return highscores[:10]

    @staticmethod
    def save_highscores(highscores: list[Highscore],
                        path: str = "data/highscores.json") -> None:
        """Save the top 10 highscores to a JSON file.

        Args:
            highscores: List of highscore objects to save.
            path: Path where the JSON file will be written.
        """

        top_scores = sorted(
            highscores, key=lambda h: h.score, reverse=True)[:10]

        data: list[dict[str, Any]] = []

        for h in top_scores:
            data.append({"name": h.name.strip()[:10], "score": h.score})

        resolved_path = Parser._resolve_highscore_path(path)

        try:
            resolved_path.parent.mkdir(parents=True, exist_ok=True)
            with open(resolved_path, "w", encoding="UTF-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
        except OSError as e:
            print(f"Error saving {resolved_path}: {e}")

    @staticmethod
    def _strip_comments(raw_text: str) -> str:
        """Remove #, //, and /* */ comments from raw JSON text.

        Args:
            raw_text: Raw text read from a configuration file.

        Returns:
            Clean JSON text with all comments removed.
        """

        result: list[str] = []
        in_string: bool = False
        escaped: bool = False
        i: int = 0

        while i < len(raw_text):
            char = raw_text[i]
            next_char = raw_text[i + 1] if i + 1 < len(raw_text) else ""

            if in_string:
                result.append(char)
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    in_string = False
                i += 1
                continue

            if char == '"':
                in_string = True
                result.append(char)
                i += 1

            elif char == '#' or (char == '/' and next_char == '/'):
                while i < len(raw_text) and raw_text[i] != '\n':
                    i += 1

            elif char == '/' and next_char == '*':
                i += 2
                while i + 1 < len(raw_text) and not (raw_text[i] == '*' and
                                                     raw_text[i + 1] == '/'):
                    i += 1
                i += 2

            else:
                result.append(char)
                i += 1

        return "".join(result)

    @classmethod
    def load_config(cls, path: str) -> GameConfig:
        """Load and validate game settings from a JSON file.

        Args:
            path: Path to the configuration JSON file.

        Returns:
            A GameConfig object with validated or default values.
        """

        file_path = Path(path)
        if file_path.suffix.lower() != ".json":
            print(f"Error: The file {file_path} must be a .json")
            sys.exit(1)

        defaults = GameConfig()

        try:
            with open(path, "r", encoding="UTF-8") as file:
                raw_text: str = file.read()

            clean_text = cls._strip_comments(raw_text)
            data = json.loads(clean_text)

            if not isinstance(data, dict):
                print("Error: JSON root must be a dictionary. "
                      "Using defaults")
                return defaults

        except (FileNotFoundError, PermissionError,
                OSError, json.JSONDecodeError) as e:
            print(f"Error: {e}")
            sys.exit(1)

        return GameConfig(
            highscore_filename=cls._parse_str(data, "highscore_filename",
                                              defaults.highscore_filename),
            lives=cls._parse_int(data, "lives", defaults.lives, 1, 10),
            points_pellet=cls._parse_int(data, "points_pellet",
                                         defaults.points_pellet, 1, 10000),
            points_superpellet=cls._parse_int(data, "points_superpellet",
                                              defaults.points_superpellet,
                                              1, 10000),
            points_ghost=cls._parse_int(data, "points_ghost",
                                        defaults.points_ghost, 1, 10000),
            frightened_duration=cls._parse_float(data, "frightened_duration",
                                                 defaults.frightened_duration,
                                                 1.0, 60.0),
            level_max_time=cls._parse_float(data, "level_max_time",
                                            defaults.level_max_time,
                                            10.0, 3600.0),
            seed=cls._parse_int(data, "seed", defaults.seed, 0, 999999),
            levels=cls._parse_levels(data))

    @staticmethod
    def _parse_int(data: dict[str, Any], key: str, default: int,
                   min_val: int, max_val: int) -> int:
        """Read an integer value from config data and clamp its range.

        Args:
            data: Dictionary parsed from the config file.
            key: Name of the key to look up.
            default: Value to use if the key is missing or invalid.
            min_val: Minimum allowed integer value.
            max_val: Maximum allowed integer value.

        Returns:
            The validated integer within [min_val, max_val].
        """

        if key not in data:
            print(f"Warning: {key} is not defined. Default will be used")
            return default

        value = data[key]

        if isinstance(value, bool) or not isinstance(value, int):
            print(f"Warning: invalid type for '{key}'. "
                  f"Using default ({default})")
            return default

        if value < min_val:
            print(f"Warning: {key} is smaller than {min_val} "
                  f"Adjusted to {min_val}")
            return min_val
        elif value > max_val:
            print(f"Warning: {key} is bigger than {max_val} "
                  f"Adjusted to {max_val}")
            return max_val
        else:
            return value

    @staticmethod
    def _parse_float(data: dict[str, Any], key: str, default: float,
                     min_val: float, max_val: float) -> float:
        """Read a float value from config data and clamp its range.

        Args:
            data: Dictionary parsed from the config file.
            key: Name of the key to look up.
            default: Value to use if the key is missing or invalid.
            min_val: Minimum allowed float value.
            max_val: Maximum allowed float value.

        Returns:
            The validated float within [min_val, max_val].
        """

        if key not in data:
            print(f"Warning: {key} is not defined. Default will be used")
            return default

        value = data[key]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            print(f"Warning: invalid type for '{key}'. "
                  f"Using default ({default})")
            return default

        value = float(value)

        if not math.isfinite(value):
            print(f"Warning: invalid value for '{key}'. "
                  f"Using default ({default})")
            return default

        if value < min_val:
            print(f"Warning: {key} is smaller than {min_val} "
                  f"Adjusted to {min_val}")
            return min_val
        elif value > max_val:
            print(f"Warning: {key} is bigger than {max_val} "
                  f"Adjusted to {max_val}")
            return max_val
        else:
            return value

    @staticmethod
    def _parse_str(data: dict[str, Any], key: str, default: str) -> str:
        """Read and validate a non-empty string value from config data.

        Args:
            data: Dictionary parsed from the config file.
            key: Name of the key to look up.
            default: Value to use if the key is missing or invalid.

        Returns:
            The cleaned string value, or default if invalid.
        """

        if key not in data:
            print(f"Warning: {key} is not defined. Default will be used")
            return default

        value = data[key]

        if not isinstance(value, str) or not value.strip():
            print(f"Warning: {key} is not valid. Default will be used")
            return default

        if key == "highscore_filename":
            if not value.strip().lower().endswith(".json"):
                print(f"Warning: {key} is not valid. Default will be used")
                return default

        return value.strip()

    @classmethod
    def _parse_levels(cls, data: dict[str, Any]) -> tuple[LevelConfig, ...]:
        """Parse and validate the list of levels from config data.

        Ensures odd dimensions for each level and pads the list to at
        least 10 levels if needed.

        Args:
            data: Dictionary parsed from the config file.

        Returns:
            Tuple of validated LevelConfig objects.
        """

        raw_levels = data.get("levels")

        if not isinstance(raw_levels, list) or not raw_levels:
            print("Warning: 'levels' must be a non-empty list. "
                  "Default levels will be used")
            return GameConfig().levels

        levels: list[LevelConfig] = []

        for idx, level in enumerate(raw_levels):

            if not isinstance(level, dict):
                print(f"Warning: Level {idx} is not a valid dictionary "
                      f"and will be skipped")
                continue

            width = cls._parse_int(level, "width", default=19,
                                   min_val=19, max_val=51)
            height = cls._parse_int(level, "height", default=11,
                                    min_val=11, max_val=35)

            if width % 2 == 0:
                width -= 1
                print(f"Warning: Level {idx} width must be odd. "
                      f"Adjusted to {width}")

            if height % 2 == 0:
                height -= 1
                print(f"Warning: Level {idx} height must be odd. "
                      f"Adjusted to {height}")

            levels.append(LevelConfig(width=width, height=height))

        if len(levels) < 10:
            print("Warning: fewer than 10 levels. Padding to 10")

            while len(levels) < 10:
                if levels:
                    levels.append(levels[-1])
                else:
                    levels.append(LevelConfig())

        return tuple(levels)

    @staticmethod
    def _resolve_highscore_path(path: str) -> Path:
        """Resolve relative highscore paths against the app root directory.

        Args:
            path: Highscore file path from configuration.

        Returns:
            Resolved Path object for reading or writing highscores.
        """

        target = Path(path)
        if target.is_absolute():
            return target

        if bool(getattr(sys, "frozen", False)):
            base_dir = Path(sys.executable).resolve().parent
        else:
            base_dir = Path(__file__).resolve().parents[2]

        return base_dir / target
