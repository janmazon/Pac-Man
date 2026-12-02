from enum import Enum
from abc import ABC, abstractmethod


class Status(Enum):
    CHASE = "chase"
    FRIGHTENED = "frightened"
    EATEN = "eaten"
    SPAWN = "spawn"
    FROZEN = "frozen"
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


class Direction(Enum):
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"


class Ghost(ABC):

    _coords: tuple[int, int]
    _edible: bool
    _respawn_point: tuple[int, int]
    _status: Status
    _color: Color
    _personality: Personality
    _direction: Direction
    _respawn_timer: float

    def __init__(self, p_coords: tuple[int, int]) -> None:

        self._coords = p_coords
        self._respawn_point = p_coords
        self._edible = False
        self._status = Status.START
        self._direction = Direction.RIGHT
        self._respawn_timer = 0.0

    def getCoords(self) -> tuple[int, int]:
        return self._coords

    def getColor(self) -> Color:
        return self._color

    def getDirection(self) -> Direction:
        return self._direction

    def setDirection(self, p_direction: Direction) -> None:
        self._direction = p_direction

    def getStatus(self) -> Status:
        return self._status

    def setStatus(self, status: Status) -> None:
        self._status = status
        self._edible = (self._status == Status.FRIGHTENED)

    def isEdible(self) -> bool:
        return self._status == Status.FRIGHTENED

    def setEaten(self, respawn_delay: float = 5.0) -> None:
        self.setStatus(Status.EATEN)
        self._coords = self._respawn_point
        self._respawn_timer = respawn_delay

    def update(self, dt: float) -> None:
        if self._status == Status.EATEN:
            self._respawn_timer = max(0.0, self._respawn_timer - dt)
            if self._respawn_timer <= 0.0:
                self.setStatus(Status.CHASE)

    @abstractmethod
    def chase_pacman(self) -> None:
        pass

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

    def chase_pacman(self) -> None:
        print("Direct chase")


class Pinky(Ghost):

    _personality: Personality = Personality.PINKY
    _color: Color = Color.PINK

    def __init__(self, p_coords: tuple[int, int]) -> None:
        super().__init__(p_coords)

    def chase_pacman(self) -> None:
        print("Ambush chase")


class Inky(Ghost):

    _personality: Personality = Personality.INKY
    _color: Color = Color.CYAN

    def __init__(self, p_coords: tuple[int, int]) -> None:
        super().__init__(p_coords)

    def chase_pacman(self) -> None:
        print("Unpredictible chase")


class Clyde(Ghost):

    _personality: Personality = Personality.CLYDE
    _color: Color = Color.ORANGE

    def __init__(self, p_coords: tuple[int, int]) -> None:
        super().__init__(p_coords)

    def chase_pacman(self) -> None:
        print("Indiferent chase")
