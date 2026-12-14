import pygame
import math
import sys
from .screen import Screen
from .screen_manager import ScreenManager
from src.models import Level, Directions, Status, Ghost
from src.view import GameView
from .pause_screen import PauseScreen
from mazegenerator import MazeGenerator
from enum import Enum
from .finish_game_screen import FinishGameScreen


class Phase(Enum):
    READY = "ready"                  # banner de "Ready!"
    WAITING = "waiting"              # esperando la primera tecla; reloj parado
    PLAYING = "playing"
    HIT = "hit"                      # congelado tras el choque
    LEVEL_COMPLETE = "level_complete"


class Cheats(Enum):
    SKIP_LEVEL = "skip_level"
    INVINCIBILITY = "invincibility"
    GHOST_FREEZE = "ghost_freeze"
    EXTRA_LIVES = "extra_lives"
    INCREASE_SPEED = "increase_speed"
    GAME_OVER = "game_over"


class GameScreen(Screen):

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
        return self._phase in (Phase.WAITING, Phase.PLAYING)

    def on_enter(self) -> None:

        self._view.load_assets()          # necesita la ventana ya creada
        surface = pygame.display.get_surface()

        if surface is not None:
            self._view.resize(*surface.get_size())

    def on_resize(self, width: int, height: int) -> None:
        self._view.resize(width, height)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_SPACE:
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

        match cheat:
            case Cheats.SKIP_LEVEL:
                self._advance_level()
            case Cheats.EXTRA_LIVES:
                self._pacman.increase_lives()
            case Cheats.GHOST_FREEZE:
                self._freeze_ghosts()
            case Cheats.INCREASE_SPEED:
                self._pacman.speed_cheat()
            case Cheats.INVINCIBILITY:
                self._pacman.change_invincibility()
            case Cheats.GAME_OVER:
                self._finish_game(victory=False)

    def _freeze_ghosts(self) -> None:
        for ghost in self._ghosts:
            ghost.toggle_freeze()

    def update(self, dt: float) -> None:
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
        """Eat edible ghosts; return True if Pac-Man was hit."""
        for ghost in self._touching_ghosts():
            if ghost.is_edible():
                self._level.eat_ghost(ghost)
            elif (ghost.getStatus() != Status.EATEN
                  and not self._pacman.is_invincible()):
                self._on_ghost_hit()
                return True
        return False

    def _update_hit(self, dt: float) -> None:
        self._hit_timer -= dt
        if self._hit_timer <= 0.0:
            self._after_hit()

    def _update_level_complete(self, dt: float) -> None:
        self._level_complete_timer = max(
            0.0, self._level_complete_timer - dt)
        if self._level_complete_timer <= 0.0:
            self._advance_level()

    def _on_ghost_hit(self) -> None:
        self._pacman.lose_life()
        self._hit_timer = self._HIT_DELAY
        self._phase = Phase.HIT

    def _after_hit(self) -> None:
        if self._pacman.getLives() <= 0:
            self._finish_game(victory=False)
            return
        self._pacman.respawn()
        self._phase = Phase.PLAYING      # el reloj sigue corriendo
        for ghost in self._ghosts:
            ghost.teleport_to_respawn()

    def _touching_ghosts(self) -> list[Ghost]:
        """Ghosts whose sprite overlaps Pac-Man's right now."""
        px, py = self._pacman.get_visual_coords()
        touching: list[Ghost] = []
        for ghost in self._ghosts:
            gx, gy = ghost.get_visual_coords()
            if math.hypot(px - gx, py - gy) < self._HIT_DISTANCE:
                touching.append(ghost)
        return touching

    def _advance_level(self) -> None:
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
        except Exception as e:
            print(f"Error generating maze: {e}")
            sys.exit(1)

        self._level = Level(maze_gen.maze, cfg=cfg)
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
        self._view.draw(surface, self._time, self._level_num,
                        self._phase == Phase.READY,
                        self._phase == Phase.LEVEL_COMPLETE)

    def _finish_game(self, victory: bool = False) -> None:
        self._manager.switch(
            FinishGameScreen(self._manager, self._level.getScore(), victory))
