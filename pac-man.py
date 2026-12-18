import sys
from pathlib import Path


def show_cheats() -> None:
    """Print the list of available cheat keys in the terminal."""

    print("========= CHEAT CODES ===========")
    print("SKIP_LEVEL = L")
    print("INVINCIBILITY = I")
    print("GHOST_FREEZE = F")
    print("EXTRA_LIVES = U")
    print("INCREASE_SPEED = P")
    print("GAME_OVER = O")


def _get_config_path() -> str:
    """Return the config path from CLI args or default when packaged."""

    is_frozen = bool(getattr(sys, "frozen", False))

    if len(sys.argv) == 2:
        return sys.argv[1]

    if is_frozen and len(sys.argv) == 1:
        return str(Path(sys.executable).resolve().parent / "config.json")

    print("Usage: python3 pac-man.py <config.json>")
    sys.exit(1)


def main() -> None:
    """Parse arguments, load config and highscores, and start the game."""

    config_path = _get_config_path()

    try:
        from src.controller import App
        from src.utils import Parser
    except ModuleNotFoundError as e:
        print(f"Error: missing dependency: {e.name}. "
              f"Run 'make install' and activate '.venv' "
              f"('source .venv/bin/activate'), or launch with 'make run'.")
        sys.exit(1)

    cfg = Parser.load_config(config_path)
    highscores = Parser.load_highscores(cfg.highscore_filename)
    show_cheats()
    App(cfg).run(highscores)


if __name__ == "__main__":
    main()
