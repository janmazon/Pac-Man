import sys
from enum import Enum

import pygame
from mazegenerator import MazeGenerator

from src.models import Level
from src.view import MainMenuView
from .screen import Screen
from .screen_manager import ScreenManager
from .game_screen import GameScreen
from .highscores_screen import HighscoresScreen
from .instructions_screen import InstructionsScreen


class MainOptions(Enum):
    """Define the menu options shown on the main menu screen."""

    START = "Start Game"
    HIGHSCORES = "Highscores"
    INSTRUCTIONS = "Instructions"
    EXIT = "Exit"


class MainMenuScreen(Screen):
    """Handle user input and navigation for the main menu screen."""

    _OPTIONS: list[MainOptions] = [
        MainOptions.START, MainOptions.HIGHSCORES, MainOptions.INSTRUCTIONS,
        MainOptions.EXIT]

    def __init__(self, manager: "ScreenManager") -> None:
        """Initialize the main menu screen and its menu view.

        Args:
            manager: ScreenManager that controls screen transitions.
        """

        super().__init__(manager)
        self._view = MainMenuView([opt.value for opt in self._OPTIONS])
        self._selected: int = 0

    def on_enter(self) -> None:
        """Load main menu assets and adjust the view to the window."""

        self._view.load_assets()
        surface = pygame.display.get_surface()
        if surface is not None:
            self._view.resize(*surface.get_size())

    def on_resize(self, width: int, height: int) -> None:
        """Resize the main menu view when the window size changes.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """

        self._view.resize(width, height)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle menu navigation keys and option selection.

        Args:
            event: Pygame event received by the main menu screen.
        """

        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self._selected = (self._selected - 1) % len(self._OPTIONS)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self._selected = (self._selected + 1) % len(self._OPTIONS)
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._activate(self._selected)

    def update(self, dt: float) -> None:
        """Update the main menu screen state (no logic needed here).

        Args:
            dt: Time passed since the last frame in seconds.
        """

    def _activate(self, index: int) -> None:
        """Run the action for the selected main menu option.

        Args:
            index: Index of the chosen option in _OPTIONS.
        """

        option = self._OPTIONS[index]

        if option == MainOptions.START:
            cfg = self._manager.cfg
            level_cfg = cfg.levels[0]

            try:
                maze_gen = MazeGenerator(
                    size=(level_cfg.width, level_cfg.height),
                    seed=cfg.seed)
                maze_gen.generate(cfg.seed)
                level = Level(maze_gen.maze, cfg=cfg)
            except Exception as e:
                print(f"Error generating maze: {e}")
                sys.exit(1)

            self._manager.switch(GameScreen(self._manager, level))

        elif option == MainOptions.HIGHSCORES:
            self._manager.push(HighscoresScreen(self._manager))

        elif option == MainOptions.INSTRUCTIONS:
            self._manager.push(InstructionsScreen(self._manager))

        elif option == MainOptions.EXIT:
            pygame.event.post(pygame.event.Event(pygame.QUIT))

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the main menu on the given surface.

        Args:
            surface: Pygame surface where the menu is drawn.
        """

        self._view.draw(surface, self._selected)
