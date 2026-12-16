from typing import TYPE_CHECKING

import pygame

from src.view import InstructionsView
from .screen import Screen

if TYPE_CHECKING:
    from .screen_manager import ScreenManager


class InstructionsScreen(Screen):
    """Handle input and rendering for the instructions screen."""

    def __init__(self, manager: "ScreenManager") -> None:
        """Initialize the instructions screen and its view.

        Args:
            manager: ScreenManager that controls screen transitions.
        """

        super().__init__(manager)
        self._view = InstructionsView()

    def on_enter(self) -> None:
        """Load instructions assets and resize the view to the window."""

        self._view.load_assets()
        surface = pygame.display.get_surface()
        if surface is not None:
            self._view.resize(*surface.get_size())

    def on_resize(self, width: int, height: int) -> None:
        """Resize the instructions view when the window size changes.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """

        self._view.resize(width, height)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Close the instructions screen when Escape is pressed.

        Args:
            event: Pygame event received by the instructions screen.
        """

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._manager.pop()

    def update(self, dt: float) -> None:
        """Update the instructions screen state (no logic needed here).

        Args:
            dt: Time passed since the last frame in seconds.
        """

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the instructions view onto the given surface.

        Args:
            screen: Pygame surface where the instructions are drawn.
        """

        self._view.draw(screen)
