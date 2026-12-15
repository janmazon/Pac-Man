from enum import Enum

from .directions import Directions


class PelletType(Enum):
    """Define the types of pellets that a maze cell can hold."""

    NONE = "none"
    NORMAL = "normal"
    SUPER = "super"


class Cell:
    """Represent one cell in the maze with its walls and pellet."""

    _N: int
    _E: int
    _S: int
    _W: int
    _is_42: bool
    _pellet: PelletType

    def __init__(self, p_value: int) -> None:
        """Initialize a cell by decoding its wall bits from an integer.

        Args:
            p_value: Bitmask integer encoding the cell's four walls.
        """

        self._W = (p_value >> 3) & 1
        self._S = (p_value >> 2) & 1
        self._E = (p_value >> 1) & 1
        self._N = p_value & 1

        if p_value == 15:
            self._is_42 = True
            self._pellet = PelletType.NONE
        else:
            self._is_42 = False
            self._pellet = PelletType.NORMAL

    def getPellet(self) -> PelletType:
        """Return the type of pellet currently inside this cell."""

        return self._pellet

    def setPellet(self, p_pellet: PelletType) -> None:
        """Set the type of pellet stored in this cell.

        Args:
            p_pellet: New PelletType value for this cell.
        """

        self._pellet = p_pellet

    def has_wall(self, direction: Directions) -> bool:
        """Check whether this cell has a wall in the given direction.

        Args:
            direction: Direction to check for a wall.

        Returns:
            True if there is a wall on that side, False otherwise.
        """

        match direction:

            case Directions.NORTH:
                return self._N == 1

            case Directions.EAST:
                return self._E == 1

            case Directions.SOUTH:
                return self._S == 1

            case Directions.WEST:
                return self._W == 1

    def is_42(self) -> bool:
        """Return True if this cell belongs to the central 42 block."""

        return self._is_42

    def __str__(self) -> str:
        """Return a readable string showing the cell's four wall flags."""

        return (f"W={self._W}-S={self._S}-E={self._E}-N={self._N}")
