import pygame

from src.models import Highscore
from src.utils import Parser
from src.view import FinishGameView
from .screen import Screen
from .screen_manager import ScreenManager


class FinishGameScreen(Screen):
    """Handle player name input and highscore saving after a game ends."""

    _MAX_NAME_LENGTH: int = 10
    _PROMPT: str = "Press Enter to confirm name"

    def __init__(self, manager: "ScreenManager", score: int,
                 victory: bool = False) -> None:
        """Initialize the finish game screen with the final score.

        Args:
            manager: ScreenManager that controls screen transitions.
            score: Final score achieved by the player.
            victory: True if the player completed all levels, False
                otherwise.
        """

        super().__init__(manager)
        self._score = score
        self._name: str = ""
        self._view = FinishGameView(score, self._PROMPT, victory)

    def on_enter(self) -> None:
        """Load end-screen assets and resize the view to the window."""

        self._view.load_assets()
        surface = pygame.display.get_surface()
        if surface is not None:
            self._view.resize(*surface.get_size())

    def on_resize(self, width: int, height: int) -> None:
        """Resize the end-screen view when the window size changes.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """

        self._view.resize(width, height)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Process typing, backspace, and confirmation keyboard events.

        Args:
            event: Pygame event received by the finish game screen.
        """

        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._confirm()
        elif event.key == pygame.K_BACKSPACE:
            self._remove_character()
        else:
            self._write_character(event.unicode)

    def _write_character(self, text: str) -> None:
        """Append a valid alphanumeric character or space to the name.

        Args:
            text: Character string received from the keyboard event.
        """

        if len(self._name + text) <= self._MAX_NAME_LENGTH:
            if text.isalnum() or (text == " " and len(self._name) > 0):
                self._name += text

    def _remove_character(self) -> None:
        """Delete the last character from the player's entered name."""

        self._name = self._name[:-1] if self._name else ""

    def _confirm(self) -> None:
        """Validate the name, save the highscore, and return to the menu."""

        from .main_menu_screen import MainMenuScreen

        name = self._name.strip()
        if not name:
            self._view.show_error()
            return

        scores = self._manager.highscores
        scores.append(Highscore(name=name, score=self._score))
        scores.sort(key=lambda h: h.score, reverse=True)

        scores[:] = scores[:10]

        Parser.save_highscores(scores, self._manager.cfg.highscore_filename)
        self._manager.switch(MainMenuScreen(self._manager))

    def update(self, dt: float) -> None:
        """Update the finish game view animations or error feedback.

        Args:
            dt: Time passed since the last frame in seconds.
        """

        self._view.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the finish game view and the current name input.

        Args:
            surface: Pygame surface where the screen is drawn.
        """

        self._view.draw(surface, self._name)
