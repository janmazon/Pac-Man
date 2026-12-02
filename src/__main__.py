from .controller import App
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

    highscores = Parser.load_highscores()
    show_cheats()
    App().run(highscores)


if __name__ == "__main__":
    main()
