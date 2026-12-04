from .screen import Screen
from .screen_manager import ScreenManager
from src.models import Level
from src.view import GameView
import pygame
from .pause_screen import PauseScreen
from src.models import Directions
from mazegenerator import MazeGenerator
from enum import Enum
from .finish_game_screen import FinishGameScreen
from src.models.ghosts import Status


class Cheats(Enum):
    SKIP_LEVEL = "skip_level"
    INVINCIBILITY = "invincibility"
    GHOST_FREEZE = "ghost_freeze"
    EXTRA_LIVES = "extra_lives"
    INCREASE_SPEED = "increase_speed"
    GAME_OVER = "game_over"


class GameScreen(Screen):

    _HIT_DELAY: float = 1.5

    def __init__(self, manager: "ScreenManager", level: Level) -> None:

        super().__init__(manager)
        self._level = level
        self._view = GameView(level)
        self._pacman = level.getPacman()
        self._time: float = 300.0
        self._level_num: int = 1
        self._max_levels: int = 5
        self._ready_timer: float = 1.0
        self._level_complete_timer: float = 0.0
        self._started: bool = False
        self._hit_timer: float = 0.0

    def on_enter(self) -> None:

        self._view.load_assets()          # necesita la ventana ya creada
        surface = pygame.display.get_surface()

        if surface is not None:
            self._view.resize(*surface.get_size())

    def on_resize(self, width: int, height: int) -> None:
        self._view.resize(width, height)

    def handle_event(self, event: pygame.event.Event) -> None:

        can_move = (
            self._ready_timer <= 0.0 and self._level_complete_timer <= 0.0
            and self._hit_timer <= 0.0)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._manager.push(PauseScreen(self._manager))

        if (event.type == pygame.KEYDOWN and can_move):

            if event.key == pygame.K_l:
                self._activate_cheats(Cheats.SKIP_LEVEL)
            elif event.key == pygame.K_u:
                self._activate_cheats(Cheats.EXTRA_LIVES)
            elif event.key == pygame.K_f:
                self._activate_cheats(Cheats.GHOST_FREEZE)
            elif event.key == pygame.K_i:
                self._activate_cheats(Cheats.INVINCIBILITY)
            elif event.key == pygame.K_p:
                self._activate_cheats(Cheats.INCREASE_SPEED)
            elif event.key == pygame.K_o:
                self._activate_cheats(Cheats.GAME_OVER)
            elif event.key == pygame.K_UP or event.key == pygame.K_w:
                self._pacman.setNextDirection(Directions.NORTH)
                self._started = True
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self._pacman.setNextDirection(Directions.SOUTH)
                self._started = True
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                self._pacman.setNextDirection(Directions.WEST)
                self._started = True
            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                self._pacman.setNextDirection(Directions.EAST)
                self._started = True

    def _activate_cheats(self, cheat: Cheats) -> None:

        match cheat:
            case Cheats.SKIP_LEVEL:
                self._advance_level()
            case Cheats.EXTRA_LIVES:
                self._pacman.increase_lives()
            case Cheats.GHOST_FREEZE:
                print("TODO: Freeze Ghosts")
            case Cheats.INCREASE_SPEED:
                self._pacman.increase_speed()
            case Cheats.INVINCIBILITY:
                self._pacman.change_invincibility()
            case Cheats.GAME_OVER:
                self._finish_game(victory=False)

    def update(self, dt: float) -> None:

        if self._level_complete_timer > 0.0:
            self._level_complete_timer = max(
                0.0, self._level_complete_timer - dt)
            if self._level_complete_timer <= 0.0:
                self._advance_level()
            return

        if self._ready_timer > 0.0:
            self._ready_timer = max(0.0, self._ready_timer - dt)
            return

        if self._hit_timer > 0.0:
            self._pacman.approach_collision(dt)
            self._hit_timer -= dt
            if self._hit_timer <= 0.0:
                self._after_hit()
            return                       # todo congelado mientras tanto

        if not self._started:
            return

        self._time = max(0.0, self._time - dt)
        if self._time <= 0.0:
            self._finish_game(victory=False)
            return

        self._pacman.update(dt, self._level)
        self._level.update(dt)

        for ghost in self._level.get_ghost_at(self._pacman.getCoords()):
            if ghost.isEdible():
                self._level.eat_ghost(ghost)
            elif (ghost.getStatus() != Status.EATEN and
                  not self._pacman.isInvincible()):
                self._on_ghost_hit()
                return

        if not self._level.has_remaining_pellets():
            self._level_complete_timer = 2.0

        # Ejemplos de la logica

        """# Temporizador del nivel (90 s)
        self._time_left -= dt
        if self._time_left <= 0:
            ...  # fin de nivel por tiempo

        # Duración del modo asustado de los fantasmas
        self._frightened_timer -= dt
        if self._frightened_timer <= 0:
            self._status = Status.CHASE

        # Respawn de un fantasma comido (5 o 10 s)
        self._respawn_timer -= dt """

    def _on_ghost_hit(self) -> None:
        self._pacman.lose_life()
        self._hit_timer = self._HIT_DELAY

    def _after_hit(self) -> None:
        if self._pacman.getLives() <= 0:
            self._finish_game(victory=False)
            return
        self._pacman.respawn()
        # self._started = False # espera a que el jugador pulse una tecla

    def _advance_level(self) -> None:
        self._level_num += 1
        if self._level_num > self._max_levels:
            self._finish_game(victory=True)
            return

        saved_score = self._level.getScore()
        saved_lives = self._pacman.getLives()

        maze_gen = MazeGenerator()
        maze_gen.generate()

        self._level = Level(maze_gen.maze)
        self._level._score = saved_score
        self._pacman = self._level.getPacman()
        self._pacman._lives = saved_lives

        self._view = GameView(self._level)
        self.on_enter()
        self._time = 300.0
        self._ready_timer = 1.0
        self._started = False

    def draw(self, surface: pygame.Surface) -> None:
        self._view.draw(surface, self._time, self._level_num,
                        self._ready_timer > 0.0,
                        self._level_complete_timer > 0.0)

    def _finish_game(self, victory: bool = False) -> None:
        self._manager.switch(
            FinishGameScreen(self._manager, self._level.getScore(), victory))
