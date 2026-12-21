import pygame

from src.utils import AssetManager, ImageAsset


class InstructionsView:
    """Render the game instructions image on the screen."""

    def __init__(self) -> None:
        """Initialize the instructions view with empty image states."""

        self._bg_original: pygame.Surface | None = None
        self._bg_scaled: pygame.Surface | None = None
        self._assets_loaded: bool = False

    def load_assets(self) -> None:
        """Load the instructions background image once."""

        if self._assets_loaded:
            return

        self._bg_original = AssetManager.get_image(ImageAsset.INSTRUCTIONS)
        self._assets_loaded = True

    def resize(self, width: int, height: int) -> None:
        """Resize the instructions image to fit the window.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """

        if self._bg_original is not None:
            self._bg_scaled = pygame.transform.smoothscale(
                self._bg_original, (width, height))

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the instructions image on the screen.

        Args:
            screen: Pygame surface where the image is drawn.
        """

        if self._bg_scaled is not None:
            screen.blit(self._bg_scaled, (0, 0))
        else:
            screen.fill("black")
