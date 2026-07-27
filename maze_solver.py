"""
maze_solver.py – Algoritmos de búsqueda de caminos como generadores.

Cada función es un generator que yield-ea un dict por paso con:
  - 'explored'  : set de (r, c) ya visitados
  - 'frontier'  : lista de (r, c) en la frontera actual
  - 'current'   : (r, c) siendo procesado
  - 'path'      : [(r, c), ...] si done=True y hay solución, si no None
  - 'done'      : bool
"""

from collections import deque
import heapq


def _reconstruct_path(parent, goal):
    """Reconstruye el camino desde start hasta goal usando el dict parent."""
    path = []
    node = goal
    while node is not None:
        path.append(node)
        node = parent.get(node)
    path.reverse()
    return path


def _open_neighbors(maze, r, c):
    """Retorna las celdas vecinas accesibles (sin pared) desde (r, c)."""
    cell = maze.grid[r][c]
    neighbors = []
    if not cell.walls['N']:
        neighbors.append((r - 1, c))
    if not cell.walls['S']:
        neighbors.append((r + 1, c))
    if not cell.walls['E']:
        neighbors.append((r, c + 1))
    if not cell.walls['W']:
        neighbors.append((r, c - 1))
    return neighbors


def bfs(maze):
    """BFS (Breadth-First Search) – encuentra el camino más corto en pasos."""
    start = (0, 0)
    goal = (maze.rows - 1, maze.cols - 1)

    visited = {start}
    parent = {start: None}
    frontier = deque([start])

    while frontier:
        current = frontier.popleft()

        yield {
            'explored': visited.copy(),
            'frontier': list(frontier),
            'current': current,
            'path': None,
            'done': False,
        }

        if current == goal:
            path = _reconstruct_path(parent, goal)
            yield {
                'explored': visited,
                'frontier': [],
                'current': None,
                'path': path,
                'done': True,
            }
            return

        r, c = current
        for neighbor in _open_neighbors(maze, r, c):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                frontier.append(neighbor)

    # Sin solución (no debería ocurrir en laberinto perfecto)
    yield {'explored': visited, 'frontier': [], 'current': None, 'path': None, 'done': True}


def astar(maze):
    """A* con heurística Manhattan – equilibrio entre exploración y optimalidad."""
    start = (0, 0)
    goal = (maze.rows - 1, maze.cols - 1)

    def h(a):
        return abs(a[0] - goal[0]) + abs(a[1] - goal[1])

    g_score = {start: 0}
    parent = {start: None}
    visited = set()

    # heap entries: (f_score, g_score, (r, c))
    heap = [(h(start), 0, start)]

    while heap:
        f, g, current = heapq.heappop(heap)

        if current in visited:
            continue
        visited.add(current)

        yield {
            'explored': visited.copy(),
            'frontier': [item[2] for item in heap],
            'current': current,
            'path': None,
            'done': False,
        }

        if current == goal:
            path = _reconstruct_path(parent, goal)
            yield {
                'explored': visited,
                'frontier': [],
                'current': None,
                'path': path,
                'done': True,
            }
            return

        r, c = current
        for neighbor in _open_neighbors(maze, r, c):
            if neighbor in visited:
                continue
            tentative_g = g + 1
            if tentative_g < g_score.get(neighbor, float('inf')):
                parent[neighbor] = current
                g_score[neighbor] = tentative_g
                heapq.heappush(heap, (tentative_g + h(neighbor), tentative_g, neighbor))

    yield {'explored': visited, 'frontier': [], 'current': None, 'path': None, 'done': True}


def dfs(maze):
    """DFS (Depth-First Search) – exploración profunda, camino no necesariamente óptimo."""
    start = (0, 0)
    goal = (maze.rows - 1, maze.cols - 1)

    visited = {start}
    parent = {start: None}
    stack = [start]

    while stack:
        current = stack[-1]  # peek sin pop para mostrar la pila actual

        yield {
            'explored': visited.copy(),
            'frontier': list(stack),
            'current': current,
            'path': None,
            'done': False,
        }

        if current == goal:
            path = _reconstruct_path(parent, goal)
            yield {
                'explored': visited,
                'frontier': [],
                'current': None,
                'path': path,
                'done': True,
            }
            return

        r, c = current
        # Buscar vecino no visitado
        unvisited = [nb for nb in _open_neighbors(maze, r, c) if nb not in visited]
        if unvisited:
            neighbor = unvisited[0]   # tomar el primero (orden: N, S, E, W)
            visited.add(neighbor)
            parent[neighbor] = current
            stack.append(neighbor)
        else:
            stack.pop()   # retroceder (backtrack)

    yield {'explored': visited, 'frontier': [], 'current': None, 'path': None, 'done': True}