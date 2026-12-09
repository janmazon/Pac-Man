from .cell import Cell, PelletType
from .ghosts import Ghost
from .directions import Directions
from collections import deque


class Maze():

    UNREACHABLE: int = -1

    _map: list[list[Cell]]
    _test: list[list[int]]
    _height: int
    _width: int
    _distance_maps: dict[tuple[int, int], list[list[int]]]

    def __init__(self, mazegen: list[list[int]]) -> None:
        self._test = mazegen
        self._create_cells(mazegen)
        self._height = len(mazegen)
        self._distance_maps = {}

        if mazegen:
            self._width = len(mazegen[0])
        else:
            self._width = 0

        self._place_special_pellets()

    def _place_special_pellets(self) -> None:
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
            if not cell._is_42:
                cell.setPellet(PelletType.SUPER)

    def _create_cells(self, mazgen: list[list[int]]) -> None:

        self._map = []
        for i in range(len(mazgen)):
            self._map.append([])

            for j in range(len(mazgen[i])):

                self._map[i].append(Cell(mazgen[i][j]))

    def getCell(self, col: int, row: int) -> Cell:

        return self._map[row][col]

    def getHeight(self) -> int:

        return self._height

    def getWidth(self) -> int:

        return self._width

    def get_distance_map(
            self, target: tuple[int, int]) -> list[list[int]]:
        """Return the map to `target`; compute and store it if missing."""

        if target in self._distance_maps:
            return self._distance_maps.get(target)

        distance_map = self._calculate_distance_map(target)
        if target == (0, 0):
            print(
                f"Mapa de distancias inicializado para {target}:\n{distance_map}")

    def _calculate_distance_map(
            self, target: tuple[int, int]) -> list[list[int]]:
        """BFS from `target`; fills every reachable cell."""
        distance_map = self._new_distance_grid()
        tx, ty = target
        if not self.is_inside(tx, ty) or self._is_42(tx, ty):
            return distance_map
        queue = deque()
        queue.append(target)
        distance_map[ty][tx] = 0
        while queue:
            element = queue.popleft()
            ex, ey = element
            distance = distance_map[ey][ex]
            new_distance = distance + 1
            neighbours_list = self.get_accessible_neighbours(ex, ey)

            for _, neighbour in neighbours_list:
                nx, ny = neighbour
                neighbour_distance = distance_map[ny][nx]
                if neighbour_distance != -1:
                    if new_distance < neighbour_distance:
                        distance_map[ny][nx] = new_distance
                else:
                    queue.append(neighbour)
                    distance_map[ny][nx] = new_distance
        return distance_map

    def _new_distance_grid(self) -> list[list[int]]:
        """ Grid of height x width filled with UNREACHABLE. """
        rows = self._height    # filas    -> y -> primer índice  -> len(grid)

        # columnas -> x -> segundo índice -> len(grid[0])
        cols = self._width

        grid: list[list[int]] = []

        for _ in range(rows):
            row: list[int] = []
            for _ in range(cols):
                row.append(self.UNREACHABLE)

            grid.append(row)

        return grid

    def get_accessible_neighbours(
        self, x: int, y: int
    ) -> list[tuple[Directions, tuple[int, int]]]:
        """Return (direction, (nx, ny)) for every neighbour reachable in one step.

        A neighbour is accessible if it is inside the maze, there is no wall
        between it and (x, y), and it is not part of the "42" block.
        Returns an empty list if (x, y) is not a valid cell.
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
        """True if (x, y) is within the maze bounds."""
        return 0 <= x < self._width and 0 <= y < self._height

    def _is_42(self, x: int, y: int) -> bool:
        return self.getCell(x, y).is_42()

    def _calculate_flood_fill(self, coords: tuple[int, int]) -> None:

        x, y = coords
        distance_map: list[list[int]] = [[]]

        distance_map[x][y] = 0

        self._calculate_neighbours(x, y, distance_map)

    def _calculate_neighbours(self, x: int, y: int,
                              distance_map: list[list[int]]) -> None:
        """A method that will calculate the distance of the neighbours of the given coords (x, y)"""
        pass

    # Test methods

    def print_info(self) -> None:
        print(f"Hello I'm Maze and this is my list:\n{self._test}")
        print(f"Celda (0, 0): {self._map[0][0].__str__()}")
        print(f"Celda (1, 0): {self._map[1][0].__str__()}")
        print(f"Celda (0, 1): {self._map[0][1].__str__()}")
