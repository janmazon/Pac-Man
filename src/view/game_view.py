import pygame

from src.models.level import Level
from src.models import Directions, Status, PacMan
from src.models.cell import PelletType
from src.utils import AssetManager, ImageAsset, SheetAsset


class GameView:
    """Render the maze, pellets, Pac-Man, ghosts, HUD, and banners."""

    _MARGIN_X_RATIO: float = 0.12
    _MARGIN_Y_RATIO: float = 0.18

    _HUD_LIVES: int = 0
    _HUD_TIME: int = 1
    _HUD_LEVEL: int = 2
    _HUD_SCORE: int = 3

    _GHOST_FRIGHTENED_BLUE: int = 0
    _GHOST_FRIGHTENED_WHITE: int = 1
    _GHOST_EATEN_EYES: int = 2

    def __init__(self, p_level: Level) -> None:
        """Initialize the game view for a given level.

        Args:
            p_level: Current game level to render.
        """

        self._level = p_level
        self._scale: int = 40
        self._offset_x: int = 0
        self._offset_y: int = 0

        self._pacman_src: list[pygame.Surface] = []
        self._ghost_src: dict[str, list[pygame.Surface]] = {}
        self._pacman_frames: list[pygame.Surface] = []
        self._ghost_frames: dict[str, list[pygame.Surface]] = {}
        self._ghost_states_src: list[pygame.Surface] = []
        self._ghost_states_frames: list[pygame.Surface] = []

        self._bg_original: pygame.Surface | None = None
        self._bg_scaled: pygame.Surface | None = None
        self._walls_surface: pygame.Surface | None = None
        self._assets_loaded: bool = False

        self._pellet_src: pygame.Surface | None = None
        self._superpellet_src: pygame.Surface | None = None
        self._pellet_img: pygame.Surface | None = None
        self._superpellet_img: pygame.Surface | None = None

        self._hud_src: list[pygame.Surface] = []
        self._hud_icons: list[pygame.Surface] = []
        self._hud_font: pygame.font.Font | None = None
        self._hud_y: int = 10
        self._hud_frame_src: pygame.Surface | None = None
        self._hud_frame_img: pygame.Surface | None = None

        self._ready_overlay: pygame.Surface | None = None
        self._ready_src: pygame.Surface | None = None
        self._ready_img: pygame.Surface | None = None
        self._level_complete_src: pygame.Surface | None = None
        self._level_complete_img: pygame.Surface | None = None

    @property
    def _wall_width(self) -> int:
        """Return the wall thickness in pixels based on the scale."""

        return max(1, self._scale // 10)

    @property
    def _pellet_radius(self) -> int:
        """Return the fallback pellet radius in pixels."""

        return max(1, self._scale // 12)

    def world_to_screen(self, x: float, y: float) -> tuple[float, float]:
        """Convert maze grid coordinates to screen pixel coordinates.

        Args:
            x: Horizontal coordinate in the maze grid.
            y: Vertical coordinate in the maze grid.

        Returns:
            A tuple (screen_x, screen_y) in pixels.
        """

        return (
            x * self._scale + self._offset_x,
            y * self._scale + self._offset_y,
        )

    def load_assets(self) -> None:
        """Load all game sprites, backgrounds, and banners once."""

        if self._assets_loaded:
            return

        self._pacman_src = AssetManager.get_sheet(SheetAsset.PACMAN)
        self._ghost_states_src = AssetManager.get_sheet(
            SheetAsset.GHOSTS_STATES)
        self._hud_src = AssetManager.get_sheet(SheetAsset.HUD_ICONS)
        self._hud_frame_src = AssetManager.get_image(ImageAsset.HUD_FRAME)

        ghost_files: dict[str, SheetAsset] = {
            "RED": SheetAsset.BLINKY,
            "PINK": SheetAsset.PINKY,
            "CYAN": SheetAsset.INKY,
            "ORANGE": SheetAsset.CLYDE,
        }

        for color_name, sheet in ghost_files.items():
            self._ghost_src[color_name] = AssetManager.get_sheet(sheet)

        self._bg_original = AssetManager.get_image(ImageAsset.BG_GAME)
        self._pellet_src = AssetManager.get_image(ImageAsset.PELLET)
        self._superpellet_src = AssetManager.get_image(ImageAsset.SUPERPELLET)
        self._ready_src = AssetManager.get_image(ImageAsset.READY)
        self._level_complete_src = AssetManager.get_image(
            ImageAsset.LEVEL_COMPLETE)

        self._assets_loaded = True

    def resize(self, win_w: int, win_h: int) -> None:
        """Recalculate layout and resize all cached images and walls.

        Args:
            win_w: New window width in pixels.
            win_h: New window height in pixels.
        """

        self._update_layout(win_w, win_h)
        self._rescale_assets(win_w, win_h)
        self._build_walls_surface(win_w, win_h)

    def draw(self, screen: pygame.Surface, elapsed_seconds: float = 0.0,
             level_num: int = 1, show_ready: bool = True,
             show_level_complete: bool = False) -> None:
        """Draw the full game scene, HUD, and optional status banner.

        Args:
            screen: Pygame surface where the game is drawn.
            elapsed_seconds: Remaining time in seconds for the level.
            level_num: Current level number.
            show_ready: Whether to show the "Ready" banner.
            show_level_complete: Whether to show the level complete
                banner.
        """

        if self._bg_scaled is not None:
            screen.blit(self._bg_scaled, (0, 0))
        else:
            screen.fill("white")

        self._draw_map(screen)
        self._draw_pacman(screen)
        self._draw_ghosts(screen)
        self._draw_hud(screen, elapsed_seconds, level_num)

        banner: pygame.Surface | None = None
        if show_level_complete:
            banner = self._level_complete_img
        elif show_ready:
            banner = self._ready_img

        if banner is not None:
            if self._ready_overlay is not None:
                screen.blit(self._ready_overlay, (0, 0))

            center = (screen.get_width() // 2, screen.get_height() // 2)
            screen.blit(banner, banner.get_rect(center=center))

    def _rescale_assets(self, win_w: int, win_h: int) -> None:
        """Resize all sprites, images, overlays, and fonts to the window.

        Args:
            win_w: Current window width in pixels.
            win_h: Current window height in pixels.
        """

        entity_px = max(1, int(self._scale * 0.7))
        size = (entity_px, entity_px)

        self._pacman_frames = [
            pygame.transform.smoothscale(f, size) for f in self._pacman_src]

        self._ghost_states_frames = [
            pygame.transform.smoothscale(f, size)
            for f in self._ghost_states_src]

        self._ghost_frames = {
            name: [pygame.transform.smoothscale(f, size) for f in frames]
            for name, frames in self._ghost_src.items()}

        if self._bg_original is not None:
            self._bg_scaled = pygame.transform.smoothscale(
                self._bg_original, (win_w, win_h))

        if self._pellet_src is not None:
            p_size = max(1, int(self._scale * 0.4))
            self._pellet_img = pygame.transform.smoothscale(
                self._pellet_src, (p_size, p_size))

        if self._superpellet_src is not None:
            sp_size = max(1, int(self._scale * 0.70))
            self._superpellet_img = pygame.transform.smoothscale(
                self._superpellet_src, (sp_size, sp_size))

        frame_h = max(28, int(win_h * 0.088))
        max_frame_w = int(win_w * 0.175)
        frame_w = min(int(frame_h * 2.35), max_frame_w)
        frame_h = int(frame_w / 2.35)

        if self._hud_frame_src is not None:
            self._hud_frame_img = pygame.transform.smoothscale(
                self._hud_frame_src, (frame_w, frame_h))

        self._ready_overlay = pygame.Surface((win_w, win_h), pygame.SRCALPHA)
        self._ready_overlay.fill((0, 0, 0, 150))

        if self._ready_src is not None:
            orig_w, orig_h = self._ready_src.get_size()
            target_h = max(1, int(win_h * 0.28))
            target_w = max(1, int(target_h * (orig_w / orig_h)))
            self._ready_img = pygame.transform.smoothscale(
                self._ready_src, (target_w, target_h))

        if self._level_complete_src is not None:
            orig_w, orig_h = self._level_complete_src.get_size()
            target_h = max(1, int(win_h * 0.28))
            target_w = max(1, int(target_h * (orig_w / orig_h)))
            self._level_complete_img = pygame.transform.smoothscale(
                self._level_complete_src, (target_w, target_h))

        icon_size = max(14, int(frame_h * 0.34))
        self._hud_icons = [
            pygame.transform.smoothscale(f, (icon_size, icon_size))
            for f in self._hud_src
        ]

        font_size = max(16, int(frame_h * 0.38))
        self._hud_font = pygame.font.Font(None, font_size)
        self._hud_font.set_bold(True)

    def _update_layout(self, win_w: int, win_h: int) -> None:
        """Calculate tile scale, maze offsets, and HUD vertical position.

        Args:
            win_w: Current window width in pixels.
            win_h: Current window height in pixels.
        """

        maze_map = self._level.getMaze().getMap()
        rows = len(maze_map)
        cols = len(maze_map[0])

        avail_w = win_w - 2 * int(win_w * self._MARGIN_X_RATIO)
        avail_h = win_h - 2 * int(win_h * self._MARGIN_Y_RATIO)

        self._scale = max(1, min(avail_w // cols, avail_h // rows))
        self._offset_x = (win_w - self._scale * cols) // 2
        self._offset_y = (win_h - self._scale * rows) // 2

        self._hud_y = max(12, int(win_h * 0.070))

    def _draw_pacman(self, screen: pygame.Surface) -> None:
        """Draw Pac-Man at its current position and facing direction.

        Args:
            screen: Pygame surface where Pac-Man is drawn.
        """

        pacman = self._level.getPacman()
        x, y = pacman.get_visual_coords()
        cx, cy = self.world_to_screen(x + 0.5, y + 0.5)

        idx = pacman.getPacManFrame()
        if len(self._pacman_frames) > idx:
            frame = self._pacman_frames[idx]
            frame = self._rotate_pacman(pacman, frame)
            screen.blit(frame, frame.get_rect(center=(cx, cy)))
        else:
            pygame.draw.circle(
                screen, "yellow", (cx, cy), self._scale * 0.35)

    def _rotate_pacman(
            self, pacman: PacMan, frame: pygame.Surface) -> pygame.Surface:
        """Rotate or flip the Pac-Man sprite to match its direction.

        Args:
            pacman: The Pac-Man model object.
            frame: Current animation sprite frame.

        Returns:
            The rotated or flipped sprite surface.
        """

        match pacman.getFacing():

            case Directions.EAST:
                frame = pygame.transform.rotate(frame, 0)

            case Directions.NORTH:
                frame = pygame.transform.rotate(frame, 90)

            case Directions.WEST:
                frame = pygame.transform.flip(frame, True, False)

            case Directions.SOUTH:
                frame = pygame.transform.rotate(frame, 270)

        return frame

    def _draw_ghosts(self, screen: pygame.Surface) -> None:
        """Draw all ghosts based on their position, state, and direction.

        Args:
            screen: Pygame surface where the ghosts are drawn.
        """

        dir_index = {
            Directions.NORTH: 0,
            Directions.SOUTH: 1,
            Directions.WEST: 2,
            Directions.EAST: 3,
        }
        for ghost in self._level.getGhosts():

            x, y = ghost.get_visual_coords()
            cx, cy = self.world_to_screen(x + 0.5, y + 0.5)
            status = ghost.getStatus()

            if status == Status.EATEN:
                if len(self._ghost_states_frames) > self._GHOST_EATEN_EYES:
                    frame = self._ghost_states_frames[self._GHOST_EATEN_EYES]
                    screen.blit(frame, frame.get_rect(center=(cx, cy)))
                continue

            if status == Status.FRIGHTENED:
                state_idx = (
                    self._GHOST_FRIGHTENED_WHITE
                    if self._level.flash_white()
                    else self._GHOST_FRIGHTENED_BLUE
                )
                if len(self._ghost_states_frames) > state_idx:
                    frame = self._ghost_states_frames[state_idx]
                    screen.blit(
                        frame, frame.get_rect(
                            center=(cx, cy)))
                continue

            color = ghost.getColor()
            frames = self._ghost_frames.get(color.name)
            idx = dir_index[ghost.getDirection()]

            if frames and len(frames) > idx:
                frame = frames[idx]
                screen.blit(frame, frame.get_rect(center=(cx, cy)))
            else:
                pygame.draw.circle(
                    screen, color.value, (cx, cy), self._scale * 0.35
                )

    def _draw_map(self, screen: pygame.Surface) -> None:
        """Draw the maze walls, pellets, and 42 logo cells.

        Args:
            screen: Pygame surface where the maze is drawn.
        """

        if self._walls_surface is not None:
            screen.blit(self._walls_surface, (0, 0))

        maze_map = self._level.getMaze().getMap()
        for y in range(len(maze_map)):
            for x in range(len(maze_map[y])):
                if not maze_map[y][x].is_42():
                    self._draw_pellets(y, x, screen)
                else:
                    self._draw_42(y, x, screen)

    def _draw_wall(self, surface: pygame.Surface,
                   source: tuple[int, int],
                   target: tuple[int, int]) -> None:
        """Draw a single wall line with rounded ends.

        Args:
            surface: Surface where the wall segment is drawn.
            source: Start grid coordinates (x, y) of the wall.
            target: End grid coordinates (x, y) of the wall.
        """

        start = self.world_to_screen(*source)
        end = self.world_to_screen(*target)

        pygame.draw.line(
            surface,
            (255, 170, 30),
            start,
            end,
            self._wall_width
        )

        radius = max(1, self._wall_width // 2)

        pygame.draw.circle(surface, (255, 170, 30), start, radius)
        pygame.draw.circle(surface, (255, 170, 30), end, radius)

    def _build_walls_surface(self, width: int, height: int) -> None:
        """Pre-render all maze walls with a glowing effect onto a surface.

        Args:
            width: Surface width in pixels.
            height: Surface height in pixels.
        """

        maze_map = self._level.getMaze().getMap()
        result = pygame.Surface((width, height), pygame.SRCALPHA)
        maze_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        glow_surface = pygame.Surface((width, height), pygame.SRCALPHA)

        for y in range(len(maze_map)):
            for x in range(len(maze_map[y])):
                cell = maze_map[y][x]
                if cell.is_42():
                    continue

                walls = []
                if cell.has_wall(Directions.EAST):
                    walls.append(((x + 1, y), (x + 1, y + 1)))
                if cell.has_wall(Directions.WEST):
                    walls.append(((x, y), (x, y + 1)))
                if cell.has_wall(Directions.NORTH):
                    walls.append(((x, y), (x + 1, y)))
                if cell.has_wall(Directions.SOUTH):
                    walls.append(((x, y + 1), (x + 1, y + 1)))

                for source, target in walls:
                    self._draw_wall(maze_surface, source, target)

                    start = self.world_to_screen(*source)
                    end = self.world_to_screen(*target)
                    glow_width = self._wall_width * 4
                    glow_radius = max(1, glow_width // 2)

                    pygame.draw.line(
                        glow_surface, (255, 100, 0, 90),
                        start, end, glow_width
                    )
                    pygame.draw.circle(
                        glow_surface, (255, 100, 0, 90), start, glow_radius
                    )
                    pygame.draw.circle(
                        glow_surface, (255, 100, 0, 90), end, glow_radius
                    )

        small_size = (max(1, width // 6), max(1, height // 6))
        glow_small = pygame.transform.smoothscale(glow_surface, small_size)
        glow_blurred = pygame.transform.smoothscale(
            glow_small, (width, height)
        )

        result.blit(glow_blurred, (0, 0))
        result.blit(maze_surface, (0, 0))
        self._walls_surface = result

    def _draw_pellets(self, y: int, x: int, screen: pygame.Surface) -> None:
        """Draw a normal or super pellet in a cell if one is present.

        Args:
            y: Row index of the cell in the maze.
            x: Column index of the cell in the maze.
            screen: Pygame surface where the pellet is drawn.
        """

        pellet = self._level.getMaze().getCell(x, y).getPellet()
        if pellet == PelletType.NONE:
            return

        if pellet == PelletType.SUPER and any(
            ghost.getCoords() == (x, y)
            for ghost in self._level.getGhosts()
        ):
            return

        pellet_x, pellet_y = self.world_to_screen(x + 0.5, y + 0.5)
        img = (
            self._superpellet_img
            if pellet == PelletType.SUPER
            else self._pellet_img
        )

        if img is not None:
            screen.blit(img, img.get_rect(center=(pellet_x, pellet_y)))
        else:
            radius = (
                self._pellet_radius * 2
                if pellet == PelletType.SUPER
                else self._pellet_radius
            )
            pygame.draw.circle(screen, "white", (pellet_x, pellet_y), radius)

    def _draw_42(self, y: int, x: int, screen: pygame.Surface) -> None:
        """Draw a filled cell belonging to the central 42 pattern.

        Args:
            y: Row index of the cell in the maze.
            x: Column index of the cell in the maze.
            screen: Pygame surface where the cell is drawn.
        """

        sx, sy = self.world_to_screen(x, y)
        pygame.draw.rect(screen, "orange", (sx, sy, self._scale, self._scale))

    def _draw_hud(self, screen: pygame.Surface,
                  elapsed_seconds: float, level_num: int) -> None:
        """Draw the top HUD with lives, time, level number, and score.

        Args:
            screen: Pygame surface where the HUD is drawn.
            elapsed_seconds: Remaining time in seconds for the level.
            level_num: Current level number.
        """

        if self._hud_font is None or len(self._hud_icons) < 4:
            return

        lives = self._level.getPacman().getLives()
        if lives == -1:
            lives = 0
        score = self._level.getScore()
        minutes, seconds = divmod(int(elapsed_seconds), 60)

        items: list[tuple[int, str]] = [
            (self._HUD_LIVES, f"x{lives}"),
            (self._HUD_TIME, f"{minutes:02d}:{seconds:02d}"),
            (self._HUD_LEVEL, f"LVL {level_num}"),
            (self._HUD_SCORE, f"{score:05d}"),
        ]

        hud_margin = int(self._offset_x * 0.55)
        hud_w = screen.get_width() - 2 * hud_margin
        slot_w = hud_w // len(items)

        for index, (icon_idx, label) in enumerate(items):
            icon = self._hud_icons[icon_idx]
            text_surf = self._hud_font.render(label, True, (255, 225, 130))
            shadow_surf = self._hud_font.render(label, True, (25, 10, 35))

            slot_center_x = hud_margin + index * slot_w + slot_w // 2
            content_y = self._hud_y

            if self._hud_frame_img is not None:
                frame_rect = self._hud_frame_img.get_rect(
                    center=(slot_center_x, self._hud_y)
                )
                screen.blit(self._hud_frame_img, frame_rect)
                content_y = self._hud_y + int(frame_rect.height * 0.06)

            gap = max(4, icon.get_width() // 4)
            content_w = icon.get_width() + gap + text_surf.get_width()
            start_x = slot_center_x - content_w // 2

            icon_rect = icon.get_rect(midleft=(start_x, content_y))
            text_rect = text_surf.get_rect(
                midleft=(icon_rect.right + gap, content_y)
            )
            screen.blit(icon, icon_rect)
            screen.blit(shadow_surf, text_rect.move(2, 2))
            screen.blit(text_surf, text_rect)
