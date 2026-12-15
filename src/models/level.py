# Borrar el método print info

from src.factories import GhostFactory
from .maze import Maze
from .pacman import PacMan
from .ghosts import Ghost, Status
from .directions import Directions
from .cell import PelletType
from .config import GameConfig


class Level:
    """Manage the maze, Pac-Man, ghosts, score, and frightened timer."""

    _BLINK_INTERVAL: float = 0.2
    _maze: Maze
    _ghosts: list[Ghost]
    _pacman: PacMan
    _score: int
    _cheats: bool

    def __init__(self, mazegen: list[list[int]],
                 cfg: GameConfig = GameConfig()) -> None:
        """Initialize the level with a maze and game settings.

        Args:
            mazegen: 2D list of integers encoding the maze walls.
            cfg: Game configuration with lives, points, and timers.
        """

        self._maze = Maze(mazegen)
        self._initialize_pacman(cfg.lives)
        self._initialize_ghosts()
        self._score = 0
        self._cheats = False
        self._points_pellet = cfg.points_pellet
        self._points_super = cfg.points_superpellet
        self._frightened_duration = cfg.frightened_duration
        self._frightened_timer: float = 0.0
        self._points_ghost = cfg.points_ghost
        self._precompute_home_maps()

    def getMaze(self) -> Maze:
        """Return the Maze object for this level."""

        return self._maze

    def setMaze(self, p_maze: Maze) -> None:
        """Replace the current Maze object.

        Args:
            p_maze: New Maze object for the level.
        """

        self._maze = p_maze

    def getGhosts(self) -> list[Ghost]:
        """Return the list of all ghosts in this level."""

        return self._ghosts

    def setGhosts(self, p_ghosts: list[Ghost]) -> None:
        """Replace the list of ghosts in this level.

        Args:
            p_ghosts: New list of Ghost objects.
        """

        self._ghosts = p_ghosts

    def getPacman(self) -> PacMan:
        """Return the PacMan object for this level."""

        return self._pacman

    def setPacman(self, p_pacman: PacMan) -> None:
        """Replace the PacMan object in this level.

        Args:
            p_pacman: New PacMan object.
        """

        self._pacman = p_pacman

    def getScore(self) -> int:
        """Return the current player score."""

        return self._score

    def setScore(self, score: int) -> None:
        """Set the current player score.

        Args:
            score: New score value.
        """

        self._score = score

    def getFrightenedTimer(self) -> float:
        """Return the remaining frightened mode time in seconds."""

        return self._frightened_timer

    def setFrightenedTimer(self, timer: float) -> None:
        """Set the remaining frightened mode time.

        Args:
            timer: New timer value in seconds.
        """

        self._frightened_timer = timer

    def _initialize_pacman(self, lives: int = 3) -> None:
        """Create Pac-Man at the center cell of the maze.

        Args:
            lives: Initial number of lives for Pac-Man.
        """

        center_x = self._maze.getWidth() // 2
        center_y = self._maze.getHeight() // 2
        self._pacman = PacMan((center_x, center_y), lives)

    def _initialize_ghosts(self) -> None:
        """Create the four ghosts in the corners and face them inward."""

        col = self._maze.getWidth() - 1
        row = self._maze.getHeight() - 1
        self._ghosts = GhostFactory.create_all(col, row)
        px, py = self._pacman.getCoords()

        for ghost in self._ghosts:
            gx, gy = ghost.getCoords()
            dx = px - gx
            dy = py - gy
            if abs(dx) >= abs(dy):
                direction = Directions.EAST if dx > 0 else Directions.WEST
            else:
                direction = Directions.SOUTH if dy > 0 else Directions.NORTH
            ghost.setDirection(direction)

    def consume_pellet(self, coords: tuple[int, int]) -> None:
        """Eat a pellet at the given cell, add points, and update ghosts.

        Args:
            coords: Grid coordinates (x, y) of the cell to check.
        """

        x, y = coords
        cell = self._maze.getCell(x, y)
        pellet = cell.getPellet()

        if pellet == PelletType.NORMAL:
            cell.setPellet(PelletType.NONE)
            self._score += self._points_pellet

        elif pellet == PelletType.SUPER:
            cell.setPellet(PelletType.NONE)
            self._score += self._points_super
            self._frightened_timer = self._frightened_duration

            for ghost in self._ghosts:
                if ghost.getStatus() != Status.EATEN:
                    ghost.setStatus(Status.FRIGHTENED)

    def has_ghost(self, coords: tuple[int, int]) -> bool:
        """Check whether any ghost is currently on the given cell.

        Args:
            coords: Grid coordinates (x, y) to check.

        Returns:
            True if a ghost is on that cell, False otherwise.
        """

        collision: bool = False
        for ghost in self._ghosts:
            if ghost.getCoords() == coords:
                collision = True
                break

        return collision

    def has_remaining_pellets(self) -> bool:
        """Return True if at least one pellet is still left in the maze."""

        for y in range(self._maze.getHeight()):
            for x in range(self._maze.getWidth()):
                if self._maze.getCell(x, y).getPellet() != PelletType.NONE:
                    return True
        return False

    def update(self, dt: float) -> None:
        """Update the frightened timer and reset ghosts when it expires.

        Args:
            dt: Time passed since the last frame in seconds.
        """

        if self._frightened_timer > 0.0:
            self._frightened_timer = max(0.0, self._frightened_timer - dt)
            if self._frightened_timer <= 0.0:
                for ghost in self._ghosts:
                    if ghost.getStatus() == Status.FRIGHTENED:
                        ghost.setStatus(Status.CHASE)

    def flash_white(self) -> bool:
        """Return True when frightened ghosts should blink white."""

        blink_window = self._frightened_duration / 3.0
        if (self._frightened_timer <= 0.0 or
                self._frightened_timer >= blink_window):
            return False
        elapsed_blink = blink_window - self._frightened_timer
        return int(elapsed_blink / self._BLINK_INTERVAL) % 2 == 0

    def get_ghost_at(self, coords: tuple[int, int]) -> list[Ghost]:
        """Return all ghosts located at the given grid coordinates.

        Args:
            coords: Grid coordinates (x, y) to check.

        Returns:
            List of Ghost objects on that cell.
        """

        return [g for g in self._ghosts if g.getCoords() == coords]

    def eat_ghost(self, ghost: Ghost) -> None:
        """Mark a ghost as eaten and add ghost points to the score.

        Args:
            ghost: The Ghost object that was eaten by Pac-Man.
        """

        ghost.setEaten()
        self._score += self._points_ghost

    def activate_cheats(self) -> None:
        """Mark cheats as active for this level."""

        self._cheats = True

    def _precompute_home_maps(self) -> None:
        """Calculate and cache distance maps to each ghost's respawn."""

        for ghost in self._ghosts:
            self._maze.get_distance_map(ghost.getRespawn())

    def print_info(self) -> None:

        self._pacman.print_info()
        for i in range(0, 4):
            self._ghosts[i].print_info()

        self._maze.print_info()
