import pygame

from src.utils import AssetManager, ImageAsset, SheetAsset


class PauseView:
    """Render the pause menu overlay on top of the game screen."""

    def __init__(self, options: list[str]) -> None:
        """Initialize the pause menu view with its menu options.

        Args:
            options: List of text labels to show in the pause menu.
        """

        self._options = options
        self._size: tuple[int, int] = (0, 0)
        self._overlay: pygame.Surface | None = None
        self._title_font: pygame.font.Font | None = None
        self._option_font: pygame.font.Font | None = None
        self._pacman_src: list[pygame.Surface] = []
        self._pacman_frames: list[pygame.Surface] = []
        self._scale: int = 40

        self._assets_loaded: bool = False

        self._paused_src: pygame.Surface | None = None
        self._paused_img: pygame.Surface | None = None

    def load_assets(self) -> None:
        """Load pause banner and menu icons from disk (once)."""

        if self._assets_loaded:
            return

        self._paused_src = AssetManager.get_image(ImageAsset.PAUSED)
        self._pacman_src = AssetManager.get_sheet(SheetAsset.PACMAN)

        self._assets_loaded = True

    def resize(self, width: int, height: int) -> None:
        """Resize fonts, overlay, and images to fit the window.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """

        self._size = (width, height)
        self._overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        self._overlay.fill((0, 0, 0, 150))
        self._title_font = pygame.font.Font(None, height // 8)
        self._option_font = pygame.font.Font(None, height // 16)
        self._scale = max(1, int(self._option_font.get_height() * 0.9))
        self._rescale_assets()

        if self._paused_src is not None:
            orig_w, orig_h = self._paused_src.get_size()
            target_h = max(1, int(height * 0.26))
            target_w = max(1, int(target_h * (orig_w / orig_h)))
            self._paused_img = pygame.transform.smoothscale(
                self._paused_src, (target_w, target_h))

    def draw(self, screen: pygame.Surface, selected: int) -> None:
        """Draw the pause menu on the screen if assets are ready.

        Args:
            screen: Pygame surface where the menu is drawn.
            selected: Index of the currently selected option.
        """

        if (self._overlay is None or self._title_font is None
                or self._option_font is None):
            return

        self._draw_menu(screen, selected)

    def _draw_menu(self, screen: pygame.Surface, selected: int) -> None:
        """Draw the dark overlay, pause title, options, and cursor.

        Args:
            screen: Pygame surface where the menu is drawn.
            selected: Index of the currently selected option.
        """

        if (self._overlay is None or self._title_font is None
                or self._option_font is None):
            return

        screen.blit(self._overlay, (0, 0))

        w, h = self._size
        if self._paused_img is not None:
            screen.blit(
                self._paused_img,
                self._paused_img.get_rect(center=(w // 2, h // 5)))
        else:
            title = self._title_font.render("PAUSED", True, "yellow")
            screen.blit(title, title.get_rect(center=(w // 2, h // 5)))

        for i, label in enumerate(self._options):
            color = "yellow" if i == selected else "white"
            surf = self._option_font.render(label, True, color)
            y = h // 2 + i * (h // 10)
            rect = surf.get_rect(center=(w // 2, y))
            screen.blit(surf, rect)

            if i == selected:
                gap = rect.height // 2

                if self._pacman_frames:
                    sprite = self._pacman_frames[3]
                    sprite_rect = sprite.get_rect(
                        midright=(rect.left - gap, rect.centery))
                    screen.blit(sprite, sprite_rect)
                else:
                    radius = rect.height // 3
                    pygame.draw.circle(
                        screen, "yellow",
                        (rect.left - gap - radius, rect.centery), radius)

    def _rescale_assets(self) -> None:
        """Resize the Pac-Man selector sprites to the current scale."""

        size = (self._scale, self._scale)
        self._pacman_frames = [
            pygame.transform.smoothscale(f, size) for f in self._pacman_src]
