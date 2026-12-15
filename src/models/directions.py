from enum import Enum


class Directions(Enum):
    """Represent the four movement directions as (dx, dy) steps."""

    NORTH = (0, -1)
    EAST = (1, 0)
    SOUTH = (0, 1)
    WEST = (-1, 0)

    @property
    def opposite(self) -> "Directions":
        """Return the opposite direction of the current one."""

        dx, dy = self.value
        return Directions((-dx, -dy))
