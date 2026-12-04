from typing import TYPE_CHECKING
import pygame
from .screen import Screen
from src.view import InstructionsView

if TYPE_CHECKING:
    from .screen_manager import ScreenManager


class InstructionsScreen(Screen):

    def __init__(self, manager: "ScreenManager") -> None:
        super().__init__(manager)
        self._view = InstructionsView()

    def on_enter(self) -> None:
        self._view.load_assets()
        surface = pygame.display.get_surface()
        if surface is not None:
            self._view.resize(*surface.get_size())

    def on_resize(self, width: int, height: int) -> None:
        self._view.resize(width, height)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._manager.pop()

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen: pygame.Surface) -> None:
        self._view.draw(screen)
