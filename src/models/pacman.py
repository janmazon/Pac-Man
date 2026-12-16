# Borrar el metodo print info

from typing import TYPE_CHECKING

from .directions import Directions

if TYPE_CHECKING:
    from .level import Level


class PacMan:
    """Represent the player character, movement, lives, and cheats."""

    _PACMAN_SEQUENCE: tuple[int, ...] = (3, 2, 1, 0, 1, 2)
    _FRAME_DURATION: float = 0.04
    _NORMAL_SPEED: float = 3.5
    _CHEAT_SPEED: float = _NORMAL_SPEED + 3.0

    _coords: tuple[int, int]
    _lives: int
    _respawn_point: tuple[int, int]
    _cheats: bool
    _invincible: bool
    _speed: float
    _facing: Directions
    _prev_coords: tuple[int, int]
    _move_progress: float
    _next_direction: Directions
    _is_moving: bool
    _animation_timer: float

    def __init__(self, p_coords: tuple[int, int], p_lives: int) -> None:
        """Initialize Pac-Man at a starting cell with a number of lives.

        Args:
            p_coords: Starting (x, y) grid coordinates in the maze.
            p_lives: Initial number of lives for the player.
        """

        self._coords = p_coords
        self._lives = p_lives
        self._respawn_point = p_coords
        self._cheats = False
        self._invincible = False
        self._speed = self._NORMAL_SPEED
        self._facing = Directions.EAST
        self._prev_coords = p_coords
        self._move_progress = 1.0
        self._next_direction = Directions.EAST
        self._is_moving = False
        self._animation_timer = 0.0

    def getCoords(self) -> tuple[int, int]:
        """Return Pac-Man's current (x, y) grid coordinates."""

        return self._coords

    def getLives(self) -> int:
        """Return the current number of remaining lives."""

        return self._lives

    def setLives(self, lives: int) -> None:
        """Set the number of remaining lives.

        Args:
            lives: New number of lives for Pac-Man.
        """

        self._lives = lives

    def getFacing(self) -> Directions:
        """Return the direction Pac-Man is currently facing."""

        return self._facing

    def setFacing(self, direction: Directions) -> None:
        """Set the direction Pac-Man is facing.

        Args:
            direction: New facing direction.
        """

        self._facing = direction

    def setNextDirection(self, direction: Directions) -> None:
        """Store the next direction requested by the player.

        Args:
            direction: Desired next movement direction.
        """

        self._next_direction = direction

    def getPacManFrame(self) -> int:
        """Return the current sprite frame index for the mouth animation."""

        step = int(self._animation_timer / self._FRAME_DURATION)
        return self._PACMAN_SEQUENCE[step % len(self._PACMAN_SEQUENCE)]

    def is_speed_cheat(self) -> bool:
        """Return True if Pac-Man's speed cheat is currently active."""

        return self._cheats

    def lose_life(self) -> None:
        """Decrease Pac-Man's lives by one and reset the animation timer."""

        self._lives = max(-1, self._lives - 1)
        self._animation_timer = 0.0

    def respawn(self) -> None:
        """Reset Pac-Man to its starting cell and stop its movement."""

        self._coords = self._respawn_point
        self._prev_coords = self._respawn_point
        self._move_progress = 1.0
        self._is_moving = False
        self._facing = Directions.EAST
        self._next_direction = Directions.EAST

    def _move(self, direction: Directions, level: "Level") -> bool:
        """Move Pac-Man one cell in the given direction if there is no wall.

        Args:
            direction: Direction to try moving toward.
            level: Current game level containing the maze.

        Returns:
            True if Pac-Man moved to the next cell, False if blocked.
        """

        x, y = self._coords
        self._facing = direction

        cell = level.getMaze().getCell(x, y)
        if not cell.has_wall(direction):

            dx, dy = direction.value
            self._coords = (x + dx, y + dy)
            self._prev_coords = (x, y)
            return True

        return False

    def update(self, dt: float, level: "Level") -> None:
        """Update Pac-Man's position, pellet eating, and animation.

        Args:
            dt: Time passed since the last frame in seconds.
            level: Current game level containing the maze and pellets.
        """

        if self._move_progress < 1.0:
            self._is_moving = True

            if self._next_direction == self._facing.opposite:
                x, y = self._coords
                self._coords = self._prev_coords
                self._prev_coords = (x, y)
                self._move_progress = 1.0 - self._move_progress
                self._facing = self._next_direction

            self._move_progress += self._speed * dt
            if self._move_progress >= 1.0:
                self._move_progress = 1.0
                self._prev_coords = self._coords

        if self._move_progress >= 1.0:
            level.consume_pellet(self._coords)
            rest = self._move_progress - 1.0
            self._facing = self._next_direction
            if self._move(self._facing, level):
                self._move_progress = min(rest, 0.99)
                self._is_moving = True
            else:
                self._move_progress = 1.0
                self._prev_coords = self._coords
                self._is_moving = False

        if self._is_moving:
            self._animation_timer += dt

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

    def increase_lives(self) -> None:
        """Add one extra life to Pac-Man."""

        self._lives += 1

    def speed_cheat(self) -> None:
        """Toggle between normal movement speed and increased cheat speed."""

        if self._cheats:
            self._cheats = False
            self._speed = self._NORMAL_SPEED
        else:
            self._cheats = True
            self._speed = self._CHEAT_SPEED

    def change_invincibility(self) -> None:
        """Toggle Pac-Man's invincibility cheat on or off."""

        self._invincible = not self._invincible

    def is_invincible(self) -> bool:
        """Return True if Pac-Man is currently invincible."""

        return self._invincible

    def print_info(self) -> None:
        """Print Pac-Man's current coordinates, lives, and direction."""

        print("Hello I'm PacMan")
        print(f"My coords are: {self._coords}")
        print(f"My lives are: {self._lives}")
        print(f"I'm facing: {self._facing.name}")
