from abc import ABC, abstractmethod
from enum import Enum
from typing import TYPE_CHECKING

from .directions import Directions

if TYPE_CHECKING:
    from .level import Level


class Status(Enum):
    """Represent the possible movement and gameplay states of a ghost."""

    CHASE = "chase"
    FRIGHTENED = "frightened"
    EATEN = "eaten"
    START = "start"


class Personality(Enum):
    """Identify each of the four classic Pac-Man ghost personalities."""

    BLINKY = "blinky"
    PINKY = "pinky"
    INKY = "inky"
    CLYDE = "clyde"


class Color(Enum):
    """Define the display colors associated with the ghosts."""

    RED = "red"
    PINK = "pink"
    CYAN = "cyan"
    ORANGE = "orange"


class Ghost(ABC):
    """Base class for all ghosts, handling movement, states, and pathing."""

    _NORMAL_SPEED: float = 2.0
    _EATEN_SPEED_FACTOR: float = 5.0

    _coords: tuple[int, int]
    _edible: bool
    _respawn_point: tuple[int, int]
    _status: Status
    _color: Color
    _personality: Personality
    _direction: Directions
    _respawn_timer: float
    _move_progress: float
    _prev_coords: tuple[int, int]
    _frozen: bool
    _previous_target: tuple[int, int] | None
    _chase_map: list[list[int]] | None

    def __init__(self, p_coords: tuple[int, int]) -> None:
        """Initialize a ghost at its starting and respawn coordinates.

        Args:
            p_coords: Starting (x, y) grid coordinates in the maze.
        """

        self._coords = p_coords
        self._respawn_point = p_coords
        self._edible = False
        self._status = Status.START
        self._direction = Directions.EAST
        self._respawn_timer = 0.0
        self._move_progress = 1.0
        self._prev_coords = p_coords
        self._frozen = False
        self._previous_target = None
        self._chase_map = None

    @property
    def _speed(self) -> float:
        """Return the current movement speed based on the ghost's status."""

        if self._status == Status.EATEN:
            return self._NORMAL_SPEED * self._EATEN_SPEED_FACTOR
        return self._NORMAL_SPEED

    def getCoords(self) -> tuple[int, int]:
        """Return the ghost's current (x, y) grid coordinates."""

        return self._coords

    def getColor(self) -> Color:
        """Return the color enum assigned to this ghost."""

        return self._color

    def getDirection(self) -> Directions:
        """Return the direction the ghost is currently moving."""

        return self._direction

    def setDirection(self, p_direction: Directions) -> None:
        """Set the ghost's current movement direction.

        Args:
            p_direction: New movement direction for the ghost.
        """

        self._direction = p_direction

    def getStatus(self) -> Status:
        """Return the current status of the ghost."""

        return self._status

    def setStatus(self, status: Status) -> None:
        """Update the ghost's status and its edible flag.

        Args:
            status: New status for the ghost.
        """

        self._status = status
        self._edible = (self._status == Status.FRIGHTENED)

    def getRespawn(self) -> tuple[int, int]:
        """Return the (x, y) coordinates where this ghost respawns."""

        return self._respawn_point

    def setRespawn(self, coords: tuple[int, int]) -> None:
        """Set the respawn coordinates for this ghost.

        Args:
            coords: New (x, y) respawn grid coordinates.
        """

        self._respawn_point = coords

    def setEaten(self, respawn_delay: float = 5.0) -> None:
        """Mark the ghost as eaten and start its respawn wait timer.

        Args:
            respawn_delay: Seconds to wait at respawn before chasing again.
        """

        self.setStatus(Status.EATEN)
        self._respawn_timer = respawn_delay

    def getPersonality(self) -> Personality:
        """Return the personality of this ghost."""

        return self._personality

    def is_edible(self) -> bool:
        """Return True if the ghost is frightened and can be eaten."""

        return self._status == Status.FRIGHTENED

    def toggle_freeze(self) -> None:
        """Toggle the ghost freeze cheat on or off for this ghost."""

        self._frozen = not self._frozen

    def is_frozen(self) -> bool:
        """Return True if the ghost is currently frozen."""

        return self._frozen

    def _move(self, direction: Directions, dt: float) -> None:
        """Advance smooth movement and step into the next cell when ready.

        Args:
            direction: Direction in which the ghost is moving.
            dt: Time passed since the last frame in seconds.
        """

        x, y = self._coords
        dx, dy = direction.value

        if self._move_progress < 1.0:
            self._move_progress += self._speed * dt

        if self._move_progress >= 1.0:
            rest = self._move_progress - 1.0
            self._move_progress = min(rest, 0.99)
            self._coords = (x + dx, y + dy)
            self._prev_coords = (x, y)
            self._direction = direction

    def chase_target(self, target: tuple[int, int],
                     level: "Level", dt: float) -> None:
        """Move toward or away from a target cell using direct distance.

        When frightened, the ghost picks the direction that moves farthest
        from the target. Otherwise, it moves closer to the target.

        Args:
            target: Target (x, y) grid coordinates.
            level: Current game level containing the maze.
            dt: Time passed since the last frame in seconds.
        """

        x, y = self._coords
        t_x, t_y = target
        cell = level.getMaze().getCell(x, y)

        valid_dirs = [d for d in Directions if not cell.has_wall(d)]
        if not valid_dirs:
            return

        if len(valid_dirs) > 1 and self._direction is not None:
            valid_dirs = [
                d for d in valid_dirs if d != self._direction.opposite
            ]

        if self._status == Status.FRIGHTENED:
            best_direction = max(
                valid_dirs,
                key=lambda d: (
                    (x + d.value[0] - t_x) ** 2
                    + (y + d.value[1] - t_y) ** 2
                ),
            )
        else:
            best_direction = min(
                valid_dirs,
                key=lambda d: (
                    (x + d.value[0] - t_x) ** 2
                    + (y + d.value[1] - t_y) ** 2
                ),
            )

        self._move(best_direction, dt)

    def _best_direction(self, level: "Level", distance_map: list[list[int]],
                        avoid_reverse: bool) -> Directions:
        """Choose the neighbor direction with the shortest path distance.

        Args:
            level: Current game level containing the maze.
            distance_map: 2D BFS grid of step counts to a target cell.
            avoid_reverse: If True, avoid turning directly backward.

        Returns:
            The best next direction to move toward the target.
        """

        maze = level.getMaze()
        neighbours = maze.get_accessible_neighbours(*self._coords)

        if avoid_reverse and len(neighbours) > 1:
            opposite = self._direction.opposite
            neighbours = [n for n in neighbours if n[0] != opposite]

        distances: list[tuple[Directions, int]] = []
        for direction, (nx, ny) in neighbours:
            distance = distance_map[ny][nx]
            if distance != maze.UNREACHABLE:
                distances.append((direction, distance))

        if not distances:
            return self._direction

        best_direction, _ = min(distances, key=lambda pair: pair[1])

        return best_direction

    def _next_direction_home(self, level: "Level") -> Directions:
        """Find the next direction back to the ghost's respawn corner.

        Args:
            level: Current game level containing the maze.

        Returns:
            The direction that leads closer to the respawn cell.
        """

        respawn_map = level.getMaze().get_distance_map(self._respawn_point)
        return self._best_direction(level, respawn_map, avoid_reverse=False)

    def return_home(self, level: "Level", dt: float) -> None:
        """Move an eaten ghost back to respawn and wait until it recovers.

        Args:
            level: Current game level containing the maze.
            dt: Time passed since the last frame in seconds.
        """

        if self._coords != self._respawn_point:
            direction = self._next_direction_home(level)
            self._move(direction, dt)
            return

        if self._move_progress < 1.0:
            self._move_progress = min(
                1.0, self._move_progress + self._speed * dt)
            return

        self._respawn_timer = max(0.0, self._respawn_timer - dt)
        if self._respawn_timer <= 0.0:
            self.setStatus(Status.CHASE)

    @abstractmethod
    def chase_target_tile(self, level: "Level") -> tuple[int, int]:
        """Return the target (x, y) cell this ghost aims for while chasing.

        Args:
            level: Current game level with Pac-Man and maze state.

        Returns:
            The target (x, y) grid coordinates.
        """

    def chase(self, level: "Level", dt: float) -> None:
        """Follow the shortest path to this ghost's chase target cell.

        Args:
            level: Current game level containing the maze.
            dt: Time passed since the last frame in seconds.
        """

        target = self.chase_target_tile(level)
        if target != self._previous_target or self._chase_map is None:
            self._chase_map = level.getMaze().calculate_distance_map(target)
            self._previous_target = target

        direction = self._best_direction(level, self._chase_map, True)
        self._move(direction, dt)

    def get_visual_coords(self) -> tuple[float, float]:
        """Return smooth interpolated (x, y) coordinates for drawing.

        Returns:
            A tuple (x, y) between the previous cell and current cell.
        """

        prev_x, prev_y = self._prev_coords
        current_x, current_y = self._coords
        x = prev_x + (current_x - prev_x) * self._move_progress
        y = prev_y + (current_y - prev_y) * self._move_progress

        return (x, y)

    def _pick_walkable(
            self, level: "Level", candidates: list[tuple[int, int]],
            fallback: tuple[int, int]) -> tuple[int, int]:
        """Return the first walkable cell from candidates, or fallback.

        Args:
            level: Current game level containing the maze.
            candidates: Preferred (x, y) cells ordered by priority.
            fallback: Safe walkable (x, y) cell used if none match.

        Returns:
            The chosen walkable (x, y) grid coordinates.
        """

        maze = level.getMaze()

        for candidate in candidates:
            if maze.is_walkable(candidate):
                return candidate

        return fallback

    def teleport_to_respawn(self) -> None:
        """Immediately place the ghost back at its respawn coordinates and
        return to chase state.
        """

        self._coords = self._respawn_point
        self._prev_coords = self._respawn_point
        self._move_progress = 1.0
        self._respawn_timer = 0.0
        self.setStatus(Status.CHASE)


class Blinky(Ghost):
    """Red ghost that directly chases Pac-Man's current cell."""

    _personality: Personality = Personality.BLINKY
    _color: Color = Color.RED

    def __init__(self, p_coords: tuple[int, int]) -> None:
        """Initialize Blinky at the given starting coordinates.

        Args:
            p_coords: Starting (x, y) grid coordinates.
        """

        super().__init__(p_coords)

    def chase_target_tile(self, level: "Level") -> tuple[int, int]:
        """Target Pac-Man's exact current cell.

        Args:
            level: Current game level.

        Returns:
            Pac-Man's current (x, y) coordinates.
        """

        return level.getPacman().getCoords()


class Pinky(Ghost):
    """Pink ghost that ambushes cells ahead of Pac-Man's direction."""

    _personality: Personality = Personality.PINKY
    _color: Color = Color.PINK
    _LOOKAHEAD: int = 3

    def __init__(self, p_coords: tuple[int, int]) -> None:
        """Initialize Pinky at the given starting coordinates.

        Args:
            p_coords: Starting (x, y) grid coordinates.
        """

        super().__init__(p_coords)

    def chase_target_tile(self, level: "Level") -> tuple[int, int]:
        """Target a walkable cell ahead of Pac-Man's facing direction.

        Args:
            level: Current game level.

        Returns:
            The chosen ambush (x, y) coordinates.
        """

        pacman = level.getPacman()
        px, py = pacman.getCoords()
        dx, dy = pacman.getFacing().value

        candidates = [(px + dx * k, py + dy * k)
                      for k in range(self._LOOKAHEAD, 0, -1)]

        return self._pick_walkable(level, candidates, (px, py))


class Inky(Ghost):
    """Cyan ghost with its own chase target behavior."""

    _personality: Personality = Personality.INKY
    _color: Color = Color.CYAN
    _PIVOT_AHEAD: int = 2

    def __init__(self, p_coords: tuple[int, int]) -> None:
        """Initialize Inky at the given starting coordinates.

        Args:
            p_coords: Starting (x, y) grid coordinates.
        """

        super().__init__(p_coords)

    def chase_target_tile(self, level: "Level") -> tuple[int, int]:
        """Target the mirror of Blinky's position around a pivot cell.

        The pivot is the cell a few tiles ahead of Pac-Man (self._PIVOT_AHEAD).
        The vector from Blinky to the pivot is doubled, and the target is
        where it ends. If that cell is not walkable, the target moves back
        along the vector towards the pivot, and finally to Pac-Man's own cell.

        Args:
            level: Current game level with Pac-Man, Blinky, and the maze.

        Returns:
            The target (x, y) grid coordinates, always a walkable cell.
        """

        blinky = next(
            (g for g in level.getGhosts()
             if g.getPersonality() == Personality.BLINKY),
            None)

        pacman = level.getPacman()
        px, py = pacman.getCoords()
        fx, fy = pacman.getFacing().value

        pivot_x, pivot_y = (px + fx * self._PIVOT_AHEAD,
                            py + fy * self._PIVOT_AHEAD)

        if blinky is None:
            return (px, py)

        bx, by = blinky.getCoords()

        vx, vy = (pivot_x - bx, pivot_y - by)

        n = max(abs(vx), abs(vy))

        candidates: list[tuple[int, int]] = []
        if n == 0:
            candidates.append((pivot_x, pivot_y))
        else:

            for j in range(n, -1, -1):
                cx = pivot_x + vx * j / n
                cy = pivot_y + vy * j / n
                candidate = (round(cx), round(cy))
                candidates.append(candidate)

        return self._pick_walkable(level, candidates, (px, py))


class Clyde(Ghost):
    """Orange ghost that chases when far and retreats when too close."""

    _personality: Personality = Personality.CLYDE
    _color: Color = Color.ORANGE
    _RETREAT_DISTANCE: int = 6

    def __init__(self, p_coords: tuple[int, int]) -> None:
        """Initialize Clyde at the given starting coordinates.

        Args:
            p_coords: Starting (x, y) grid coordinates.
        """

        super().__init__(p_coords)

    def chase_target_tile(self, level: "Level") -> tuple[int, int]:
        """Target Pac-Man when far away, or retreat to respawn when close.

        Args:
            level: Current game level.

        Returns:
            Pac-Man's coordinates if far, or Clyde's respawn coordinates.
        """

        px, py = level.getPacman().getCoords()
        gx, gy = self._coords

        dx = px - gx
        dy = py - gy

        far: bool = dx**2 + dy**2 > self._RETREAT_DISTANCE**2

        return (px, py) if far else self._respawn_point
