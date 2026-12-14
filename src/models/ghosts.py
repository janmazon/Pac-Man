from enum import Enum
from typing import TYPE_CHECKING
from abc import ABC, abstractmethod
from .directions import Directions

if TYPE_CHECKING:
    from .level import Level


class Status(Enum):
    CHASE = "chase"
    FRIGHTENED = "frightened"
    EATEN = "eaten"
    SPAWN = "spawn"
    START = "start"


class Personality(Enum):

    BLINKY = "blinky"
    PINKY = "pinky"
    INKY = "inky"
    CLYDE = "clyde"


class Color(Enum):

    RED = "red"
    PINK = "pink"
    CYAN = "cyan"
    ORANGE = "orange"
    BLUE = "blue"


class Ghost(ABC):

    _NORMAL_SPEED: float = 1.5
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
        if self._status == Status.EATEN:
            return self._NORMAL_SPEED * self._EATEN_SPEED_FACTOR
        return self._NORMAL_SPEED

    def getCoords(self) -> tuple[int, int]:
        return self._coords

    def getColor(self) -> Color:
        return self._color

    def getDirection(self) -> Directions:
        return self._direction

    def setDirection(self, p_direction: Directions) -> None:
        self._direction = p_direction

    def getStatus(self) -> Status:
        return self._status

    def setStatus(self, status: Status) -> None:
        self._status = status
        self._edible = (self._status == Status.FRIGHTENED)

    def getRespawn(self) -> tuple[int, int]:
        return self._respawn_point

    def setRespawn(self, coords: tuple[int, int]) -> None:
        self._respawn_point = coords

    def setEaten(self, respawn_delay: float = 5.0) -> None:
        self.setStatus(Status.EATEN)
        self._respawn_timer = respawn_delay

    def is_edible(self) -> bool:
        return self._status == Status.FRIGHTENED

    def toggle_freeze(self) -> None:
        self._frozen = not self._frozen

    def is_frozen(self) -> bool:
        return self._frozen

    def _move(self, direction: Directions, dt: float) -> None:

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

    def chase_target(
            self, target: tuple[int, int],
            level: "Level", dt: float) -> None:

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

    def _best_direction(
            self, level: "Level", distance_map: list[list[int]],
            avoid_reverse: bool) -> Directions:
        """Direction of the neighbour with the smallest distance."""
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

        # TODO 3: si no hay candidatos, devolver None
        if not distances:
            print(
                f"SIN CANDIDATOS en {self._coords}, objetivo {self._previous_target}")
        best_direction, _ = min(distances, key=lambda pair: pair[1])

        return best_direction

    def _next_direction_home(self, level: "Level") -> Directions:
        respawn_map = level.getMaze().get_distance_map(self._respawn_point)
        return self._best_direction(level, respawn_map, avoid_reverse=False)

    def return_home(self, level: "Level", dt: float) -> None:
        """Run to the respawn point; once there, count the respawn timer."""
        if self._coords != self._respawn_point:
            direction = self._next_direction_home(level)
            self._move(direction, dt)
            return

        # _coords ya es el destino, pero visualmente puede faltar un tramo
        if self._move_progress < 1.0:
            self._move_progress = min(
                1.0, self._move_progress + self._speed * dt)
            return

        self._respawn_timer = max(0.0, self._respawn_timer - dt)
        if self._respawn_timer <= 0.0:
            self.setStatus(Status.CHASE)

    @abstractmethod
    def chase_target_tile(self, level: "Level") -> tuple[int, int]:
        """Cell this ghost wants to reach while in CHASE mode."""

    def chase(self, level: "Level", dt: float) -> None:
        target = self.chase_target_tile(level)
        if target != self._previous_target or self._chase_map is None:
            print(f"[{self._personality.value}] recalculo: "
                  f"{self._previous_target} -> {target}")
            self._chase_map = level.getMaze().calculate_distance_map(target)
            self._previous_target = target

        direction = self._best_direction(level, self._chase_map, True)
        self._move(direction, dt)

    def get_visual_coords(self) -> tuple[float, float]:

        prev_x, prev_y = self._prev_coords
        current_x, current_y = self._coords
        x = prev_x + (current_x - prev_x) * self._move_progress
        y = prev_y + (current_y - prev_y) * self._move_progress

        return (x, y)

    def _pick_walkable(
            self, level: "Level", candidates: list[tuple[int, int]],
            fallback: tuple[int, int]) -> tuple[int, int]:
        """Return the first walkable candidate, or `fallback` if none is.

        `candidates` must be ordered from most to least preferred.
        `fallback` must be walkable (the caller guarantees it).
        """
        maze = level.getMaze()

        # TODO: recorrer los candidatos en orden
        #       - si maze.is_walkable(candidato): devolverlo
        for candidate in candidates:
            if maze.is_walkable(candidate):
                return candidate
        # TODO: si ninguno vale, devolver fallback
        return fallback

    def teleport_to_respawn(self) -> None:
        self._coords = self._respawn_point
        self._prev_coords = self._respawn_point

    # Test methods

    def print_info(self) -> None:
        print(f"Hello I'm Ghost {self._personality.value}")
        print(f"My status is: {self._status.value}")
        print("And my chase is:", end="")
        self.chase_pacman()


class Blinky(Ghost):

    _personality: Personality = Personality.BLINKY
    _color: Color = Color.RED

    def __init__(self, p_coords: tuple[int, int]) -> None:
        super().__init__(p_coords)

    def chase_target_tile(self, level: "Level") -> tuple[int, int]:
        return level.getPacman().getCoords()


"""     def chase_pacman(self) -> None:
        print("Direct chase") """


class Pinky(Ghost):

    _personality: Personality = Personality.PINKY
    _color: Color = Color.PINK
    _LOOKAHEAD = 3

    def __init__(self, p_coords: tuple[int, int]) -> None:
        super().__init__(p_coords)

    def chase_target_tile(self, level: "Level") -> tuple[int, int]:
        pacman = level.getPacman()
        px, py = pacman.getCoords()
        dx, dy = pacman.getFacing().value

        candidates = [(px + dx * k, py + dy * k)
                      for k in range(self._LOOKAHEAD, 0, -1)]

        return self._pick_walkable(level, candidates, (px, py))


"""     def chase_pacman(self) -> None:
        print("Ambush chase") """


class Inky(Ghost):

    _personality: Personality = Personality.INKY
    _color: Color = Color.CYAN

    def __init__(self, p_coords: tuple[int, int]) -> None:
        super().__init__(p_coords)

    def chase_target_tile(self, level: "Level") -> tuple[int, int]:
        return level.getPacman().getCoords()


"""     def chase_pacman(self) -> None:
        print("Unpredictible chase") """


class Clyde(Ghost):

    _personality: Personality = Personality.CLYDE
    _color: Color = Color.ORANGE
    _RETREAT_DISTANCE: int = 6

    def __init__(self, p_coords: tuple[int, int]) -> None:
        super().__init__(p_coords)

    def chase_target_tile(self, level: "Level") -> tuple[int, int]:
        px, py = level.getPacman().getCoords()
        gx, gy = self._coords

        dx = px - gx
        dy = py - gy

        far: bool = dx**2 + dy**2 > self._RETREAT_DISTANCE**2

        return (px, py) if far else self._respawn_point


"""     def chase_pacman(self) -> None:
        print("Indiferent chase") """
