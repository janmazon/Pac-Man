import pygame

from src.models import Highscore, GameConfig
from .screen import Screen


class ScreenManager:
    """Manage a stack of screens and route events, updates, and drawing."""

    _highscores: list[Highscore]
    _cfg: GameConfig

    def __init__(self, highscores: list[Highscore], cfg: GameConfig) -> None:
        """Initialize the screen manager with highscores and game settings.

        Args:
            highscores: List of loaded player highscores.
            cfg: Game configuration object shared across screens.
        """

        self._stack: list[Screen] = []
        self._highscores = highscores
        self._cfg = cfg

    @property
    def cfg(self) -> GameConfig:
        """Return the shared game configuration."""

        return self._cfg

    @property
    def highscores(self) -> list[Highscore]:
        """Return the list of player highscores."""

        return self._highscores

    def push(self, screen: Screen) -> None:
        """Add a new screen to the top of the stack and activate it.

        Args:
            screen: Screen instance to push onto the stack.
        """

        self._stack.append(screen)
        screen.on_enter()

    def pop(self) -> None:
        """Remove the top screen from the stack and exit it."""

        if self._stack:
            self._stack.pop().on_exit()

    def switch(self, screen: Screen) -> None:
        """Close all open screens and replace them with a new one.

        Args:
            screen: New Screen instance to display.
        """

        while self._stack:
            self._stack.pop().on_exit()
        self.push(screen)

    @property
    def current(self) -> Screen | None:
        """Return the active screen on top of the stack, or None if empty."""

        return self._stack[-1] if self._stack else None

    def handle_event(self, event: pygame.event.Event) -> None:
        """Forward resize events to all screens and input to the top screen.

        Args:
            event: Pygame event received from the main loop.
        """

        if event.type == pygame.VIDEORESIZE:
            for screen in self._stack:
                screen.on_resize(event.w, event.h)
        if self.current:
            self.current.handle_event(event)

    def update(self, dt: float) -> None:
        """Update only the active screen at the top of the stack.

        Args:
            dt: Time passed since the last frame in seconds.
        """

        if self.current:
            self.current.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw all screens in the stack from bottom to top.

        Args:
            surface: Pygame surface where the screens are drawn.
        """

        for screen in self._stack:
            screen.draw(surface)
