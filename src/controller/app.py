import pygame

from src.models import Highscore, GameConfig
from src.utils import AssetManager
from .screen_manager import ScreenManager
from .main_menu_screen import MainMenuScreen


class App:
    """Manage the Pygame window and run the main game loop."""

    _FPS: int = 60

    def __init__(self, cfg: GameConfig) -> None:
        """Initialize the application with the game configuration.

        Args:
            cfg: Game configuration shared with the screen manager.
        """

        self._cfg: GameConfig = cfg
        self._running: bool = False

    def run(self, highscores: list[Highscore]) -> None:
        """Initialize Pygame, open the window, and run the main loop.

        Args:
            highscores: List of loaded highscores passed to the screen
                manager.
        """

        pygame.init()

        try:
            info = pygame.display.Info()
            size = (info.current_w * 2 // 3, info.current_h * 2 // 3)
            screen = pygame.display.set_mode(size, pygame.RESIZABLE)
            pygame.display.set_caption("Pac-Man")
            AssetManager.preload_all()
            clock = pygame.time.Clock()

            manager = ScreenManager(highscores, self._cfg)
            manager.switch(MainMenuScreen(manager))

            self._running = True

            while self._running and manager.current is not None:
                dt = clock.tick(self._FPS) / 1000

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self._running = False
                    else:
                        manager.handle_event(event)

                manager.update(dt)
                manager.draw(screen)
                pygame.display.flip()

        finally:
            pygame.quit()
