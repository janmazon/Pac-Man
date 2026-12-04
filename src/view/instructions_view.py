import pygame
from src.utils import AssetManager, ImageAsset


class InstructionsView:

    def __init__(self) -> None:
        self._bg_original: pygame.Surface | None = None
        self._bg_scaled: pygame.Surface | None = None
        self._assets_loaded: bool = False

    def load_assets(self) -> None:
        """Load instructions image from disk (once)."""
        if self._assets_loaded:
            return

        self._bg_original = AssetManager.get_image(ImageAsset.INSTRUCTIONS)
        self._assets_loaded = True

    def resize(self, width: int, height: int) -> None:
        """Rescale cached image to fit the window."""
        if self._bg_original is not None:
            self._bg_scaled = pygame.transform.smoothscale(
                self._bg_original, (width, height))

    def draw(self, screen: pygame.Surface) -> None:
        if self._bg_scaled is not None:
            screen.blit(self._bg_scaled, (0, 0))
        else:
            screen.fill("black")
