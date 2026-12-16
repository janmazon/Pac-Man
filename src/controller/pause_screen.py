from enum import Enum

import pygame

from src.view import PauseView
from .screen import Screen
from .screen_manager import ScreenManager
from .instructions_screen import InstructionsScreen


class PauseOptions(Enum):
    """Define the menu options shown on the pause screen."""

    CONTINUE = "Continue"
    INSTRUCTIONS = "Instructions"
    MAIN_MENU = "Main Menu"
    EXIT = "Exit Game"


class PauseScreen(Screen):
    """Handle user input and actions for the pause menu screen."""

    _OPTIONS: list[PauseOptions] = [
        PauseOptions.CONTINUE, PauseOptions.INSTRUCTIONS,
        PauseOptions.MAIN_MENU, PauseOptions.EXIT]

    def __init__(self, manager: "ScreenManager") -> None:
        """Initialize the pause screen and its menu view.

        Args:
            manager: ScreenManager that controls screen transitions.
        """

        super().__init__(manager)
        self._view = PauseView([opt.value for opt in self._OPTIONS])
        self._selected: int = 0

    def on_enter(self) -> None:
        """Load pause assets and adjust the view to the window size."""

        self._view.load_assets()
        surface = pygame.display.get_surface()
        if surface is not None:
            self._view.resize(*surface.get_size())

    def on_resize(self, width: int, height: int) -> None:
        """Resize the pause menu view when the window size changes.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """

        self._view.resize(width, height)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle menu navigation, selection, and resume keys.

        Args:
            event: Pygame event received by the pause screen.
        """

        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE or event.key == pygame.K_SPACE:
            self._manager.pop()
        elif event.key == pygame.K_UP or event.key == pygame.K_w:
            self._selected = (self._selected - 1) % len(self._OPTIONS)
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            self._selected = (self._selected + 1) % len(self._OPTIONS)
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._activate(self._selected)

    def update(self, dt: float) -> None:
        """Update the pause screen state (no logic needed here).

        Args:
            dt: Time passed since the last frame in seconds.
        """

    def _activate(self, index: int) -> None:
        """Run the action for the selected pause menu option.

        Args:
            index: Index of the chosen option in _OPTIONS.
        """

        from .main_menu_screen import MainMenuScreen

        option = self._OPTIONS[index]
        if option == PauseOptions.CONTINUE:
            self._manager.pop()
        elif option == PauseOptions.INSTRUCTIONS:
            self._manager.push(InstructionsScreen(self._manager))
        elif option == PauseOptions.MAIN_MENU:
            menu = MainMenuScreen(self._manager)
            self._manager.switch(menu)
        elif option == PauseOptions.EXIT:
            pygame.event.post(pygame.event.Event(pygame.QUIT))

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the pause menu overlay on the given surface.

        Args:
            surface: Pygame surface where the menu is drawn.
        """

        self._view.draw(surface, self._selected)
