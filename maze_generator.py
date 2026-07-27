"""
maze_generator.py – Generador de laberintos perfectos con DFS recursivo iterativo.

Utiliza el algoritmo de Recursive Backtracker (DFS con pila explícita) para
garantizar que todos los laberintos sean perfectos (un único camino entre
cualquier par de celdas, sin ciclos ni islas).
"""

import random
import itertools


class Cell:
    """Una celda del laberinto con sus cuatro paredes y estado de visita."""

    __slots__ = ('row', 'col', 'walls', 'visited')

    def __init__(self, row: int, col: int):
        self.row = row
        self.col = col
        self.walls = {'N': True, 'S': True, 'E': True, 'W': True}
        self.visited = False

    def __repr__(self) -> str:
        return f'Cell({self.row},{self.col})'


# Mapa de dirección → (delta_fila, delta_col, opuesto)
_DIR_MAP = {
    'N': (-1,  0, 'S'),
    'S': ( 1,  0, 'N'),
    'E': ( 0,  1, 'W'),
    'W': ( 0, -1, 'E'),
}


class Maze:
    """Laberinto perfecto generado con Recursive Backtracker."""

    def __init__(self, rows: int = 25, cols: int = 25):
        self.rows = rows
        self.cols = cols
        self.grid: list[list[Cell]] = [
            [Cell(r, c) for c in range(cols)] for r in range(rows)
        ]

    # ------------------------------------------------------------------
    # Acceso a celdas
    # ------------------------------------------------------------------

    def cell(self, r: int, c: int) -> Cell | None:
        """Retorna la celda en (r, c) o None si está fuera de límites."""
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return self.grid[r][c]
        return None

    def unvisited_neighbors(self, cell: Cell) -> list[tuple]:
        """Retorna lista de (vecino, dirección, opuesto) no visitados."""
        r, c = cell.row, cell.col
        result = []
        for direction, (dr, dc, opposite) in _DIR_MAP.items():
            nb = self.cell(r + dr, c + dc)
            if nb and not nb.visited:
                result.append((nb, direction, opposite))
        return result

    # ------------------------------------------------------------------
    # Generación animada
    # ------------------------------------------------------------------

    def generate(self):
        """Generator que produce pasos para animar la generación del laberinto.

        Cada yield retorna un dict con:
          - 'current'  : (row, col) de la celda activa, o None al terminar
          - 'action'   : 'carve' | 'backtrack' | 'done'
          - 'from'     : (row, col) origen o None
          - 'wall'     : dirección removida o None
          - 'done'     : bool – True en el último yield
        """
        # Reiniciar todas las celdas
        for r, c in itertools.product(range(self.rows), range(self.cols)):
            cell = self.grid[r][c]
            cell.visited = False
            cell.walls = {'N': True, 'S': True, 'E': True, 'W': True}

        start = self.grid[0][0]
        start.visited = True
        stack = [start]
        current = start

        yield {
            'current': (current.row, current.col),
            'action': 'carve',
            'from': None,
            'wall': None,
            'done': False,
        }

        while stack:
            neighbors = self.unvisited_neighbors(current)
            if neighbors:
                next_cell, direction, opposite = random.choice(neighbors)
                # Derribar paredes entre current y next_cell
                current.walls[direction] = False
                next_cell.walls[opposite] = False
                next_cell.visited = True

                prev = current
                stack.append(current)
                current = next_cell

                yield {
                    'current': (current.row, current.col),
                    'action': 'carve',
                    'from': (prev.row, prev.col),
                    'wall': direction,
                    'done': False,
                }
            else:
                # Retroceder
                prev = current
                current = stack.pop()
                yield {
                    'current': (current.row, current.col),
                    'action': 'backtrack',
                    'from': (prev.row, prev.col),
                    'wall': None,
                    'done': False,
                }

        # Señal de finalización
        yield {
            'current': None,
            'action': 'done',
            'from': None,
            'wall': None,
            'done': True,
        }

    # ------------------------------------------------------------------
    # Utilidades
    # ------------------------------------------------------------------

    def reset_visited(self):
        """Marca todas las celdas como no visitadas (útil para solucionadores)."""
        for r in range(self.rows):
            for c in range(self.cols):
                self.grid[r][c].visited = False