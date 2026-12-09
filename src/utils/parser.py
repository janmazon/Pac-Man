from src.models import Highscore
import json
from typing import Any
from pydantic import ValidationError
from pathlib import Path
import sys
from src.models import GameConfig, LevelConfig


class Parser:

    @staticmethod
    def load_highscores(path: str = "data/highscores.json") -> list[Highscore]:

        data: list[dict[str, Any]] = []

        try:
            with open(path, encoding="UTF-8") as file:
                raw = json.load(file)
                if isinstance(raw, list):
                    data = raw
        except (FileNotFoundError, json.JSONDecodeError, OSError) as e:
            print(f"Error loading {path}: {e}")
            return []

        highscores: list[Highscore] = []
        for item in data:
            try:
                highscores.append(Highscore.model_validate(item))
            except ValidationError as e:
                print(f"Validation error: {e}")

        highscores.sort(key=lambda h: h.score, reverse=True)

        return highscores

    @staticmethod
    def save_highscores(highscores: list[Highscore],
                        path: str = "data/highscores.json") -> None:

        top_scores = sorted(
            highscores, key=lambda h: h.score, reverse=True)[:10]
        data: list[dict[str, Any]] = []
        for h in top_scores:
            data.append({"name": h.name.strip()[:10], "score": h.score})

        try:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="UTF-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
        except OSError as e:
            print(f"Error saving {path}: {e}")

    @staticmethod
    def _strip_comments(raw_text: str) -> str:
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
        file_path = Path(path)
        if file_path.suffix.lower() != ".json":
            print(f"Error: The file {file_path} must be a .json")
            sys.exit(1)

        try:
            with open(path, "r", encoding="UTF-8") as file:
                raw_text: str = file.read()

            clean_text = cls._strip_comments(raw_text)
            data = json.loads(clean_text)

            if not isinstance(data, dict):
                print("Error: JSON object must be a dictionary")
                return GameConfig()

        except (FileNotFoundError, PermissionError,
                OSError, json.JSONDecodeError) as e:
            print(f"Error: {e}")
            sys.exit(1)

        return GameConfig()

    @staticmethod
    def _parse_int(data: dict[str, Any], key: str, default: int,
                   min_val: int, max_val: int) -> int:
        if key not in data:
            print(f"Warning: {key} is not defined. Default will be used")
            return default

        value = data[key]

        if isinstance(value, bool) or not isinstance(value, int):
            print(f"Warning: invalid type {value}")
            return default

        if value < min_val:
            print(f"Warning: {key} is smaller than {min_val}")
            return min_val
        elif value > max_val:
            print(f"Warning: {key} is bigger than {max_val}")
            return max_val
        else:
            return value

    @staticmethod
    def _parse_float(data: dict[str, Any], key: str, default: float,
                     min_val: float, max_val: float) -> float:
        if key not in data:
            print(f"Warning: {key} is not defined. Default will be used")
            return default

        value = data[key]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            print(f"Warning: invalid type {value}")
            return default

        value = float(value)

        if value < min_val:
            print(f"Warning: {key} is smaller than {min_val}")
            return min_val
        elif value > max_val:
            print(f"Warning: {key} is bigger than {max_val}")
            return max_val
        else:
            return value

    @staticmethod
    def _parse_str(data: dict[str, Any], key: str, default: str) -> str:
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
