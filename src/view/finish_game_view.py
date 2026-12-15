import pygame

from src.utils import AssetManager, ImageAsset


class FinishGameView:
    """Render the victory or game over screen and name input box."""

    _BLINK_INTERVAL: float = 0.475
    _ERROR_DURATION: float = 1.0

    def __init__(self, score: int, prompt: str, victory: bool = False) -> None:
        """Initialize the finish game view with score and result.

        Args:
            score: Final score achieved by the player.
            prompt: Instruction text shown at the bottom of the screen.
            victory: True if the player won, False if the player lost.
        """

        self._score = score
        self._prompt = prompt
        self._victory = victory
        self._size: tuple[int, int] = (0, 0)
        self._title_font: pygame.font.Font | None = None
        self._text_font: pygame.font.Font | None = None
        self._error_font: pygame.font.Font | None = None
        self._bg_original: pygame.Surface | None = None
        self._bg_scaled: pygame.Surface | None = None
        self._title_src: pygame.Surface | None = None
        self._title_img: pygame.Surface | None = None
        self._assets_loaded: bool = False
        self._blink_timer: float = 0.0
        self._error_timer: float = 0.0

    @property
    def _has_error(self) -> bool:
        """Return True if an input error message should be shown."""

        return self._error_timer > 0.0

    def load_assets(self) -> None:
        """Load the background and victory or defeat banner once."""

        if self._assets_loaded:
            return

        self._bg_original = AssetManager.get_image(ImageAsset.BG_MENU)
        banner_asset = (
            ImageAsset.VICTORY if self._victory else ImageAsset.DEFEAT)
        self._title_src = AssetManager.get_image(banner_asset)

        self._assets_loaded = True

    def resize(self, width: int, height: int) -> None:
        """Resize fonts, background, and title banner to the window.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """

        self._size = (width, height)
        self._title_font = pygame.font.Font(None, height // 6)
        self._text_font = pygame.font.Font(None, height // 14)
        self._error_font = pygame.font.Font(None, height // 22)

        if self._bg_original is not None:
            self._bg_scaled = pygame.transform.smoothscale(
                self._bg_original, (width, height))

        if self._title_src is not None:
            orig_w, orig_h = self._title_src.get_size()
            target_h = max(1, int(height * 0.26))
            target_w = max(1, int(target_h * (orig_w / orig_h)))
            self._title_img = pygame.transform.smoothscale(
                self._title_src, (target_w, target_h))

    def update(self, dt: float) -> None:
        """Update the prompt blink timer and error display timer.

        Args:
            dt: Time passed since the last frame in seconds.
        """

        self._blink_timer = (
            self._blink_timer + dt) % (2 * self._BLINK_INTERVAL)
        self._error_timer = max(0.0, self._error_timer - dt)

    def draw(self, screen: pygame.Surface, name: str) -> None:
        """Draw the end screen, final score, name box, and prompt.

        Args:
            screen: Pygame surface where the screen is drawn.
            name: Current text typed by the player.
        """

        if self._title_font is None or self._text_font is None:
            return

        if self._bg_scaled is not None:
            screen.blit(self._bg_scaled, (0, 0))
        else:
            screen.fill("black")

        w, h = self._size

        if self._title_img is not None:
            screen.blit(
                self._title_img,
                self._title_img.get_rect(center=(w // 2, h // 5)))
        else:
            label = "VICTORY" if self._victory else "GAME OVER"
            color = "yellow" if self._victory else "red"
            title = self._title_font.render(label, True, color)
            screen.blit(title, title.get_rect(center=(w // 2, h // 5)))

        score = self._text_font.render(
            f"Score: {self._score}", True, "white")
        screen.blit(score, score.get_rect(center=(w // 2, h * 3 // 8)))

        self._draw_name_box(screen, name)
        self._draw_prompt(screen, bool(name))

    def _draw_name_box(self, screen: pygame.Surface, name: str) -> None:
        """Draw the player name input box and optional error text.

        Args:
            screen: Pygame surface where the box is drawn.
            name: Current text typed by the player.
        """

        if self._text_font is None:
            return
        w, h = self._size
        box = pygame.Rect(0, 0, w * 2 // 5, h // 10)
        box.center = (w // 2, h // 2 + h // 12)

        color = "red" if self._has_error else "yellow"
        pygame.draw.rect(screen, color, box, width=3, border_radius=8)

        text = name if name else "Enter your name"
        text_color = "white" if name else "gray"
        surf = self._text_font.render(text, True, text_color)
        screen.blit(surf, surf.get_rect(center=box.center))

        if self._has_error and self._error_font is not None:
            msg = self._error_font.render("Name cannot be empty", True, "red")
            screen.blit(
                msg, msg.get_rect(midtop=(box.centerx, box.bottom + h // 60)))

    def _draw_prompt(self, screen: pygame.Surface, ready: bool) -> None:
        """Draw the confirmation prompt at the bottom of the screen.

        Args:
            screen: Pygame surface where the prompt is drawn.
            ready: True if the player has typed at least one character.
        """

        if self._text_font is None:
            return
        if ready and self._blink_timer >= self._BLINK_INTERVAL:
            return                          # mitad "apagada" del parpadeo
        w, h = self._size
        color = "white" if ready else "gray"
        surf = self._text_font.render(self._prompt, True, color)
        screen.blit(surf, surf.get_rect(center=(w // 2, h * 17 // 20)))

    def show_error(self) -> None:
        """Start the timer to display an empty name error message."""

        self._error_timer = self._ERROR_DURATION
