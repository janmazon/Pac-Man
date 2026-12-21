import math
import sys
from enum import Enum

import pygame
from mazegenerator import MazeGenerator

from src.models import Level, Directions, Status, Ghost
from src.view import GameView
from .screen import Screen
from .screen_manager import ScreenManager
from .pause_screen import PauseScreen
from .finish_game_screen import FinishGameScreen


class Phase(Enum):
    """Represent the gameplay phases of a level."""

    READY = "ready"
    WAITING = "waiting"
    PLAYING = "playing"
    HIT = "hit"
    LEVEL_COMPLETE = "level_complete"


class Cheats(Enum):
    """Define the cheat actions available during gameplay."""

    SKIP_LEVEL = "skip_level"
    INVINCIBILITY = "invincibility"
    GHOST_FREEZE = "ghost_freeze"
    EXTRA_LIVES = "extra_lives"
    INCREASE_SPEED = "increase_speed"
    GAME_OVER = "game_over"


class GameScreen(Screen):
    """Manage gameplay state, input, collisions, timers, and levels."""

    _HIT_DELAY: float = 1.5
    _HIT_DISTANCE: float = 0.5
    _KEY_DIRECTIONS: dict[int, Directions] = {
        pygame.K_UP: Directions.NORTH,
        pygame.K_w: Directions.NORTH,
        pygame.K_DOWN: Directions.SOUTH,
        pygame.K_s: Directions.SOUTH,
        pygame.K_LEFT: Directions.WEST,
        pygame.K_a: Directions.WEST,
        pygame.K_RIGHT: Directions.EAST,
        pygame.K_d: Directions.EAST,
    }

    _CHEAT_KEYS: dict[int, Cheats] = {
        pygame.K_l: Cheats.SKIP_LEVEL,
        pygame.K_u: Cheats.EXTRA_LIVES,
        pygame.K_f: Cheats.GHOST_FREEZE,
        pygame.K_i: Cheats.INVINCIBILITY,
        pygame.K_p: Cheats.INCREASE_SPEED,
        pygame.K_o: Cheats.GAME_OVER,
    }

    def __init__(self, manager: "ScreenManager", level: Level) -> None:
        """Initialize the game screen for the first level.

        Args:
            manager: ScreenManager that controls screen transitions.
            level: Initial Level model to play.
        """

        super().__init__(manager)
        cfg = manager.cfg
        self._level = level
        self._view = GameView(level)
        self._pacman = level.getPacman()
        self._ghosts = level.getGhosts()
        self._time: float = cfg.level_max_time
        self._level_num: int = 1
        self._max_levels: int = len(cfg.levels)
        self._ready_timer: float = 1.0
        self._level_complete_timer: float = 0.0
        self._phase = Phase.READY
        self._hit_timer: float = 0.0

    @property
    def _can_move(self) -> bool:
        """Return True if Pac-Man is allowed to process movement input."""

        return self._phase in (Phase.WAITING, Phase.PLAYING)

    def on_enter(self) -> None:
        """Load game view assets and resize the view to the window."""

        self._view.load_assets()
        surface = pygame.display.get_surface()

        if surface is not None:
            self._view.resize(*surface.get_size())

    def on_resize(self, width: int, height: int) -> None:
        """Resize the game view when the window size changes.

        Args:
            width: New window width in pixels.
            height: New window height in pixels.
        """

        self._view.resize(width, height)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Process pause, cheat, and movement keyboard events.

        Args:
            event: Pygame event received by the game screen.
        """

        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_SPACE, pygame.K_ESCAPE):
            self._manager.push(PauseScreen(self._manager))
            return
        if not self._can_move:
            return

        cheat = self._CHEAT_KEYS.get(event.key)
        if cheat is not None:
            self._activate_cheats(cheat)
            return

        direction = self._KEY_DIRECTIONS.get(event.key)
        if direction is not None:
            self._pacman.setNextDirection(direction)
            if self._phase == Phase.WAITING:
                self._phase = Phase.PLAYING

    def _activate_cheats(self, cheat: Cheats) -> None:
        """Apply the selected cheat action to the current game state.

        Args:
            cheat: Cheats enum member triggered by the player.
        """

        match cheat:
            case Cheats.SKIP_LEVEL:
                print("[CHEAT] Level skipped")
                self._advance_level()
            case Cheats.EXTRA_LIVES:
                self._pacman.increase_lives()
                lives = self._pacman.getLives()
                print(f"[CHEAT] Extra life (total: {lives})")
            case Cheats.GHOST_FREEZE:
                self._freeze_ghosts()
                frozen = bool(self._ghosts and self._ghosts[0].is_frozen())
                state = "ON" if frozen else "OFF"
                print(f"[CHEAT] Ghosts freeze: {state}")
            case Cheats.INCREASE_SPEED:
                self._pacman.speed_cheat()
                state = "ON" if self._pacman.is_speed_cheat() else "OFF"
                print(f"[CHEAT] Speed boost: {state}")
            case Cheats.INVINCIBILITY:
                self._pacman.change_invincibility()
                state = "ON" if self._pacman.is_invincible() else "OFF"
                print(f"[CHEAT] Invincibility: {state}")
            case Cheats.GAME_OVER:
                print("[CHEAT] Instant game over")
                self._finish_game(victory=False)

    def _freeze_ghosts(self) -> None:
        """Toggle the freeze cheat on all ghosts in the current level."""

        for ghost in self._ghosts:
            ghost.toggle_freeze()

    def update(self, dt: float) -> None:
        """Update the game according to the current gameplay phase.

        Args:
            dt: Time passed since the last frame in seconds.
        """

        match self._phase:
            case Phase.READY:
                self._ready_timer = max(0.0, self._ready_timer - dt)
                if self._ready_timer <= 0.0:
                    self._phase = Phase.WAITING
                    for ghost in self._ghosts:
                        ghost.setStatus(Status.CHASE)
            case Phase.HIT:
                self._update_hit(dt)
            case Phase.LEVEL_COMPLETE:
                self._update_level_complete(dt)
            case Phase.PLAYING:
                self._update_playing(dt)
            case Phase.WAITING:
                pass

    def _update_playing(self, dt: float) -> None:
        """Advance timer, Pac-Man, ghosts, collisions, and win check.

        Args:
            dt: Time passed since the last frame in seconds.
        """

        self._time = max(0.0, self._time - dt)
        if self._time <= 0.0:
            self._finish_game(victory=False)
            return

        self._pacman.update(dt, self._level)
        self._level.update(dt)
        self._update_ghosts(dt)

        if self._handle_ghost_collisions():
            return

        if not self._level.has_remaining_pellets():
            self._phase = Phase.LEVEL_COMPLETE
            self._level_complete_timer = 2.0

    def _update_ghosts(self, dt: float) -> None:
        """Update movement for all unfrozen ghosts based on their status.

        Args:
            dt: Time passed since the last frame in seconds.
        """

        target = self._pacman.getCoords()
        for ghost in self._ghosts:
            if ghost.is_frozen():
                continue
            match ghost.getStatus():
                case Status.CHASE:
                    ghost.chase(self._level, dt)
                case Status.FRIGHTENED:
                    ghost.chase_target(target, self._level, dt)
                case Status.EATEN:
                    ghost.return_home(self._level, dt)

    def _handle_ghost_collisions(self) -> bool:
        """Resolve collisions between Pac-Man and overlapping ghosts.

        Eats frightened ghosts and triggers a hit if an active ghost
        touches a non-invincible Pac-Man.

        Returns:
            True if Pac-Man was hit by a ghost, False otherwise.
        """

        for ghost in self._touching_ghosts():
            if ghost.is_edible():
                self._level.eat_ghost(ghost)
            elif (ghost.getStatus() != Status.EATEN
                  and not self._pacman.is_invincible()):
                self._on_ghost_hit()
                return True

        return False

    def _update_hit(self, dt: float) -> None:
        """Count down the freeze delay after Pac-Man loses a life.

        Args:
            dt: Time passed since the last frame in seconds.
        """

        self._hit_timer -= dt
        if self._hit_timer <= 0.0:
            self._after_hit()

    def _update_level_complete(self, dt: float) -> None:
        """Count down the banner delay before advancing to the next level.

        Args:
            dt: Time passed since the last frame in seconds.
        """

        self._level_complete_timer = max(
            0.0, self._level_complete_timer - dt)
        if self._level_complete_timer <= 0.0:
            self._advance_level()

    def _on_ghost_hit(self) -> None:
        """Remove one life from Pac-Man and enter the hit freeze phase."""

        self._pacman.lose_life()
        self._hit_timer = self._HIT_DELAY
        self._phase = Phase.HIT

    def _after_hit(self) -> None:
        """End the game if no lives remain, or respawn all entities."""

        if self._pacman.getLives() < 0:
            self._finish_game(victory=False)
            return
        self._pacman.respawn()
        self._level.setFrightenedTimer(0.0)
        self._phase = Phase.PLAYING
        for ghost in self._ghosts:
            ghost.teleport_to_respawn()

    def _touching_ghosts(self) -> list[Ghost]:
        """Return ghosts currently overlapping Pac-Man's visual position.

        Returns:
            List of Ghost instances within hit distance of Pac-Man.
        """

        px, py = self._pacman.get_visual_coords()
        touching: list[Ghost] = []
        for ghost in self._ghosts:
            gx, gy = ghost.get_visual_coords()
            if math.hypot(px - gx, py - gy) < self._HIT_DISTANCE:
                touching.append(ghost)
        return touching

    def _advance_level(self) -> None:
        """Generate and start the next level, or finish with victory."""

        self._level_num += 1
        if self._level_num > self._max_levels:
            self._finish_game(victory=True)
            return

        cfg = self._manager.cfg
        level_cfg = cfg.levels[self._level_num - 1]
        saved_score = self._level.getScore()
        saved_lives = self._pacman.getLives()

        try:
            maze_gen = MazeGenerator(size=(level_cfg.width, level_cfg.height))
            maze_gen.generate()
            self._level = Level(maze_gen.maze, cfg=cfg)
        except Exception as e:
            print(f"Error generating maze: {e}")
            sys.exit(1)

        self._level.setScore(saved_score)
        self._pacman = self._level.getPacman()
        self._pacman.setLives(saved_lives)
        self._ghosts = self._level.getGhosts()

        self._view = GameView(self._level)
        self.on_enter()
        self._time = cfg.level_max_time
        self._ready_timer = 1.0
        self._phase = Phase.READY

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the game view, HUD, and active phase banner.

        Args:
            surface: Pygame surface where the game is drawn.
        """

        self._view.draw(surface, self._time, self._level_num,
                        self._phase == Phase.READY,
                        self._phase == Phase.LEVEL_COMPLETE)

    def _finish_game(self, victory: bool = False) -> None:
        """Switch to the end-of-game screen with the final score.

        Args:
            victory: True if the player completed all levels, False
                otherwise.
        """

        self._manager.switch(
            FinishGameScreen(self._manager, self._level.getScore(), victory))
