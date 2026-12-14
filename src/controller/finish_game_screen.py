import pygame
from .screen import Screen
from .screen_manager import ScreenManager
from src.view import FinishGameView
from src.models import Highscore
from src.utils import Parser


class FinishGameScreen(Screen):

    _MAX_NAME_LENGTH: int = 10
    _PROMPT: str = "Press Enter to confirm name"

    def __init__(self, manager: "ScreenManager", score: int,
                 victory: bool = False) -> None:
        super().__init__(manager)
        self._score = score
        self._victory = victory
        self._name: str = ""
        self._view = FinishGameView(score, self._PROMPT, victory)

    def on_enter(self) -> None:
        self._view.load_assets()
        surface = pygame.display.get_surface()
        if surface is not None:
            self._view.resize(*surface.get_size())

    def on_resize(self, width: int, height: int) -> None:
        self._view.resize(width, height)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return

        # Solo flechas: cuando se escriba el nombre, W y S serán letras
        if event.key == pygame.K_RETURN:
            self._confirm()
        elif event.key == pygame.K_BACKSPACE:
            self._remove_character()
        else:
            self._write_character(event.unicode)

    def _write_character(self, text: str) -> None:

        if len(self._name + text) <= self._MAX_NAME_LENGTH:
            if text.isalnum() or (text == " " and len(self._name) > 0):
                self._name += text

    def _remove_character(self) -> None:

        self._name = self._name[:-1] if self._name else ""

    def _confirm(self) -> None:
        from .main_menu_screen import MainMenuScreen

        name = self._name.strip()
        if not name:
            self._view.show_error()
            return

        scores = self._manager.highscores
        scores.append(Highscore(name=name, score=self._score))
        scores.sort(key=lambda h: h.score, reverse=True)

        # Ahora que metemos uno mas, aunque solo se vean 10, en memoria hay 11,
        # con esto volvemos a 10
        scores[:] = scores[:10]

        Parser.save_highscores(scores, self._manager.cfg.highscore_filename)
        self._manager.switch(MainMenuScreen(self._manager))

    def update(self, dt: float) -> None:
        self._view.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        self._view.draw(surface, self._name)
