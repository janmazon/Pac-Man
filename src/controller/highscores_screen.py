import pygame

from src.view import HighscoresView
from .screen import Screen
from .screen_manager import ScreenManager


class HighscoresScreen(Screen):
    """Handle input and rendering for the highscores screen."""

    def __init__(self, manager: "ScreenManager") -> None:
        """Initialize the highscores screen and its view.

        Args:
            manager: ScreenManager that controls screen transitions.
        """

        super().__init__(manager)
        self._view = HighscoresView(manager.highscores)

    def on_enter(self) -> None:
        """Load highscores assets and resize the view to the window."""

        self._view.load_assets()
        surface = pygame.display.get_surface()
        if surface is not None:
            self._view.resize(*surface.get_size())

    def on_resize(self, width: int, height: int) -> None:
        """Resize the highscores view when the window size changes.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """

        self._view.resize(width, height)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Close the highscores screen when Escape is pressed.

        Args:
            event: Pygame event received by the highscores screen.
        """

        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self._manager.pop()

    def update(self, dt: float) -> None:
        """Update the highscores screen state (no logic needed here).

        Args:
            dt: Time passed since the last frame in seconds.
        """

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the highscores view onto the given surface.

        Args:
            surface: Pygame surface where the highscores are drawn.
        """

        self._view.draw(surface)
