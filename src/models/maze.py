# Borrar atributo test y el método print info

from collections import deque

from .cell import Cell, PelletType
from .directions import Directions


class Maze:
    """Represent the maze grid, pellets, and BFS distance maps."""

    UNREACHABLE: int = -1

    _map: list[list[Cell]]
    _test: list[list[int]]
    _height: int
    _width: int
    _distance_maps: dict[tuple[int, int], list[list[int]]]

    def __init__(self, mazegen: list[list[int]]) -> None:
        """Initialize the maze grid from a raw integer matrix.

        Args:
            mazegen: 2D list of integers encoding cell walls.
        """

        self._test = mazegen
        self._create_cells(mazegen)
        self._height = len(mazegen)
        self._distance_maps = {}

        if mazegen:
            self._width = len(mazegen[0])
        else:
            self._width = 0

        self._place_special_pellets()

    def getMap(self) -> list[list[Cell]]:
        """Return the 2D grid of Cell objects."""

        return self._map

    def getCell(self, col: int, row: int) -> Cell:
        """Return the cell located at the given column and row.

        Args:
            col: Horizontal x index in the maze.
            row: Vertical y index in the maze.

        Returns:
            The Cell object at (col, row).
        """

        return self._map[row][col]

    def getHeight(self) -> int:
        """Return the number of rows in the maze."""

        return self._height

    def getWidth(self) -> int:
        """Return the number of columns in the maze."""

        return self._width

    def get_distance_map(self, target: tuple[int, int]) -> list[list[int]]:
        """Return the distance map to a target, caching it if needed.

        Args:
            target: Target (x, y) grid coordinates.

        Returns:
            2D list with shortest step counts to the target cell.
        """

        if target in self._distance_maps:
            return self._distance_maps[target]

        distance_map = self.calculate_distance_map(target)
        self._distance_maps[target] = distance_map
        return distance_map

    def _place_special_pellets(self) -> None:
        """Clear the center pellet and place super pellets in corners."""

        if self._width == 0 or self._height == 0:
            return

        center = self.getCell(self._width // 2, self._height // 2)
        center.setPellet(PelletType.NONE)

        max_x = self._width - 1
        max_y = self._height - 1
        corners = [
            (0, 0),
            (max_x, 0),
            (0, max_y),
            (max_x, max_y),
        ]
        for x, y in corners:
            cell = self.getCell(x, y)
            if not cell.is_42():
                cell.setPellet(PelletType.SUPER)

    def _create_cells(self, mazegen: list[list[int]]) -> None:
        """Build the 2D list of Cell objects from raw maze integers.

        Args:
            mazegen: 2D list of integers encoding cell walls.
        """

        self._map = []
        for i in range(len(mazegen)):
            self._map.append([])

            for j in range(len(mazegen[i])):

                self._map[i].append(Cell(mazegen[i][j]))

    def calculate_distance_map(
            self, target: tuple[int, int]) -> list[list[int]]:
        """Compute shortest distances from every cell to a target via BFS.

        Args:
            target: Target (x, y) grid coordinates.

        Returns:
            2D list where each value is steps to target or UNREACHABLE.
        """

        distance_map = self._new_distance_grid()
        tx, ty = target
        if not self.is_inside(tx, ty) or self._is_42(tx, ty):
            return distance_map
        queue: deque[tuple[int, int]] = deque()
        queue.append(target)
        distance_map[ty][tx] = 0
        while queue:
            element = queue.popleft()
            ex, ey = element
            distance = distance_map[ey][ex]
            new_distance = distance + 1
            neighbours_list = self.get_accessible_neighbours(ex, ey)

            for _, (nx, ny) in neighbours_list:
                if distance_map[ny][nx] == self.UNREACHABLE:
                    distance_map[ny][nx] = new_distance
                    queue.append((nx, ny))

        return distance_map

    def _new_distance_grid(self) -> list[list[int]]:
        """Create a maze-sized 2D grid filled with UNREACHABLE."""

        rows = self._height
        cols = self._width

        grid: list[list[int]] = []

        for _ in range(rows):
            row: list[int] = []
            for _ in range(cols):
                row.append(self.UNREACHABLE)

            grid.append(row)

        return grid

    def get_accessible_neighbours(
            self, x: int, y: int) -> list[tuple[Directions, tuple[int, int]]]:
        """Return all valid adjacent cells reachable in one step.

        Args:
            x: Horizontal coordinate of the current cell.
            y: Vertical coordinate of the current cell.

        Returns:
            List of (direction, (nx, ny)) tuples for open neighbours.
        """

        neighbours: list[tuple[Directions, tuple[int, int]]] = []

        if not self.is_inside(x, y) or self._is_42(x, y):
            return neighbours

        cell = self.getCell(x, y)

        for direction in Directions:
            dx, dy = direction.value
            nx, ny = x + dx, y + dy

            if not self.is_inside(nx, ny):
                continue
            if cell.has_wall(direction):
                continue
            if self._is_42(nx, ny):
                continue

            neighbours.append((direction, (nx, ny)))

        return neighbours

    def is_inside(self, x: int, y: int) -> bool:
        """Check whether the coordinates are inside the maze bounds.

        Args:
            x: Horizontal coordinate to check.
            y: Vertical coordinate to check.

        Returns:
            True if (x, y) is within the maze, False otherwise.
        """

        return 0 <= x < self._width and 0 <= y < self._height

    def _is_42(self, x: int, y: int) -> bool:
        """Check whether a cell belongs to the central 42 block.

        Args:
            x: Horizontal coordinate of the cell.
            y: Vertical coordinate of the cell.

        Returns:
            True if the cell is part of the 42 pattern, False otherwise.
        """

        return self.getCell(x, y).is_42()

    def is_walkable(self, coords: tuple[int, int]) -> bool:
        """Check whether an entity can move into the given cell.

        Args:
            coords: Grid coordinates (x, y) to check.

        Returns:
            True if inside the maze and not a 42 cell, False otherwise.
        """

        return self.is_inside(*coords) and not self._is_42(*coords)

    def print_info(self) -> None:
        print(f"Hello I'm Maze and this is my list:\n{self._test}")
        print(f"Celda (0, 0): {self._map[0][0].__str__()}")
        print(f"Celda (1, 0): {self._map[1][0].__str__()}")
        print(f"Celda (0, 1): {self._map[0][1].__str__()}")
