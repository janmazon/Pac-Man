from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from .screen_manager import ScreenManager


class Screen(ABC):
    """Abstract base class for every screen in the game."""

    def __init__(self, manager: "ScreenManager") -> None:
        """Initialize the screen with a reference to the screen manager.

        Args:
            manager: ScreenManager that controls screen transitions.
        """

        self._manager = manager

    def on_enter(self) -> None:
        """Run setup tasks when the screen becomes active."""

    def on_exit(self) -> None:
        """Run cleanup tasks when the screen is removed."""

    def on_resize(self, width: int, height: int) -> None:
        """Handle a window size change.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        """Process a single Pygame input or window event.

        Args:
            event: Pygame event received by the application.
        """

    @abstractmethod
    def update(self, dt: float) -> None:
        """Update the screen logic for the current frame.

        Args:
            dt: Time passed since the last frame in seconds.
        """

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """Draw the screen content onto the given surface.

        Args:
            surface: Pygame surface where the screen is drawn.
        """
