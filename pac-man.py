import sys
from src.controller import App
from src.utils import Parser


def show_cheats() -> None:

    print("========= CHEAT CODES ===========")
    print("SKIP_LEVEL = L")
    print("INVINCIBILITY = I")
    print("GHOST_FREEZE = F")
    print("EXTRA_LIVES = U")
    print("INCREASE_SPEED = P")
    print("GAME_OVER = O")


def main() -> None:

    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py <config.json>")
        sys.exit(1)

    cfg = Parser.load_config(sys.argv[1])
    highscores = Parser.load_highscores(cfg.highscore_filename)
    show_cheats()
    App(cfg).run(highscores)


if __name__ == "__main__":
    main()
