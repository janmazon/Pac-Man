from enum import Enum


class Directions(Enum):
    NORTH = (0, -1)
    EAST = (1, 0)
    SOUTH = (0, 1)
    WEST = (-1, 0)

    @property
    def opposite(self) -> "Directions":
        dx, dy = self.value
        return Directions((-dx, -dy))
