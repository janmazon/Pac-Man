import sys
from enum import Enum

import pygame


class ImageAsset(Enum):
    """Store file paths and alpha settings for single game images."""

    BG_MENU = ("assets/background.png", False)
    BG_GAME = ("assets/game_background.png", False)
    TITLE = ("assets/title.png", True)
    HIGHSCORES = ("assets/highscores.png", True)
    PAUSED = ("assets/paused.png", True)
    PELLET = ("assets/pellet.png", True)
    SUPERPELLET = ("assets/superpellet.png", True)
    HUD_FRAME = ("assets/hud_frame.png", True)
    READY = ("assets/ready.png", True)
    LEVEL_COMPLETE = ("assets/level_complete.png", True)
    DEFEAT = ("assets/defeat.png", True)
    VICTORY = ("assets/victory.png", True)
    INSTRUCTIONS = ("assets/instructions.png", False)


class SheetAsset(Enum):
    """Store file paths and frame counts for game sprite sheets."""

    PACMAN = ("assets/pacman.png", 4)
    BLINKY = ("assets/blinky.png", 4)
    PINKY = ("assets/pinky.png", 4)
    INKY = ("assets/inky.png", 4)
    CLYDE = ("assets/clyde.png", 4)
    HUD_ICONS = ("assets/hud_icons.png", 4)
    GHOSTS_STATES = ("assets/ghosts_states.png", 3)


class AssetManager:
    """Load, split, and cache images and sprite sheets for the game."""

    _images: dict[ImageAsset, pygame.Surface] = {}
    _sheets: dict[SheetAsset, list[pygame.Surface]] = {}

    @classmethod
    def get_image(cls, asset: ImageAsset) -> pygame.Surface:
        """Load an image from disk or return it from the cache.

        Args:
            asset: ImageAsset enum member to load.

        Returns:
            The loaded Pygame surface for the requested image.
        """

        if asset in cls._images:
            return cls._images[asset]

        path, alpha = asset.value
        try:
            raw = pygame.image.load(path)
            surface = raw.convert_alpha() if alpha else raw.convert()
            cls._images[asset] = surface
            return surface

        except (pygame.error, FileNotFoundError) as e:
            print(f"Error loading {path}: {e}")
            sys.exit(1)

    @classmethod
    def get_sheet(cls, asset: SheetAsset) -> list[pygame.Surface]:
        """Load a sprite sheet, split it into frames, and cache them.

        Args:
            asset: SheetAsset enum member to load and split.

        Returns:
            List of Pygame surfaces, one for each animation frame.
        """

        if asset in cls._sheets:
            return cls._sheets[asset]

        path, n_frames = asset.value
        frames: list[pygame.Surface] = []
        try:
            sheet = pygame.image.load(path).convert_alpha()
            frame_w = sheet.get_width() // n_frames
            frame_h = sheet.get_height()

            for i in range(n_frames):
                frame = pygame.Surface((frame_w, frame_h), pygame.SRCALPHA)
                frame.blit(sheet, (0, 0), (i * frame_w, 0, frame_w, frame_h))
                frames.append(frame)

            cls._sheets[asset] = frames
            return frames

        except (pygame.error, FileNotFoundError) as e:
            print(f"Error loading {path}: {e}")
            sys.exit(1)

    @classmethod
    def preload_all(cls) -> None:
        """Load and cache all game images and sprite sheets at startup."""

        for image in ImageAsset:
            cls.get_image(image)

        for sheet in SheetAsset:
            cls.get_sheet(sheet)
