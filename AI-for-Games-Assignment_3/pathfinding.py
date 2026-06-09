import heapq
import math
from vec2 import Vec2
from settings import CELL_SIZE

class GridMap:
    def __init__(self, width, height, obstacles, cell_size=CELL_SIZE):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.cols = width // cell_size
        self.rows = height // cell_size
        self.obstacles = obstacles

    def in_bounds(self, node):
        x, y = node
        return 0 <= x < self.cols and 0 <= y < self.rows

    def cell_center(self, node):
        x, y = node
        return Vec2((x + 0.5) * self.cell_size, (y + 0.5) * self.cell_size)

    def world_to_cell(self, p):
        x = max(0, min(self.cols - 1, int(p.x // self.cell_size)))
        y = max(0, min(self.rows - 1, int(p.y // self.cell_size)))
        return (x, y)

    def blocked(self, node):
        p = self.cell_center(node)
        if p.x < 0 or p.y < 0 or p.x >= self.width or p.y >= self.height:
            return True
        return any(obs.inflate_contains(p, 8.0) for obs in self.obstacles)

    def neighbors(self, node):
        x, y = node
        dirs = [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
        for dx, dy in dirs:
            nxt = (x + dx, y + dy)
            if not self.in_bounds(nxt) or self.blocked(nxt):
                continue
            if abs(dx) + abs(dy) == 2:
                if self.blocked((x + dx, y)) or self.blocked((x, y + dy)):
                    continue
                cost = math.sqrt(2)
            else:
                cost = 1.0
            yield nxt, cost

    def line_of_sight(self, a, b, step=8.0):
        d = b - a
        dist = d.length()
        if dist < 1e-6:
            return True
        direction = d / dist
        t = 0.0
        while t <= dist:
            p = a + direction * t
            if any(obs.inflate_contains(p, 6.0) for obs in self.obstacles):
                return False
            t += step
        return True


def heuristic(a, b, mode="euclidean"):
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    if mode == "manhattan":
        return dx + dy
    if mode == "weighted":
        return 1.25 * math.hypot(dx, dy)
    return math.hypot(dx, dy)


def reconstruct(came_from, current):
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def search(grid, start, goal, algorithm="astar", heuristic_mode="euclidean"):
    if grid.blocked(start) or grid.blocked(goal):
        return [], {"expanded": 0, "cost": math.inf}
    open_heap = []
    heapq.heappush(open_heap, (0.0, start))
    came_from = {}
    g_cost = {start: 0.0}
    expanded = 0
    closed = set()

    while open_heap:
        _, current = heapq.heappop(open_heap)
        if current in closed:
            continue
        closed.add(current)
        expanded += 1
        if current == goal:
            return reconstruct(came_from, current), {"expanded": expanded, "cost": g_cost[current]}
        for nxt, edge_cost in grid.neighbors(current):
            new_cost = g_cost[current] + edge_cost
            if new_cost < g_cost.get(nxt, math.inf):
                g_cost[nxt] = new_cost
                came_from[nxt] = current
                priority = new_cost
                if algorithm == "astar":
                    priority += heuristic(nxt, goal, heuristic_mode)
                heapq.heappush(open_heap, (priority, nxt))
    return [], {"expanded": expanded, "cost": math.inf}


def cells_to_world(grid, cells):
    return [grid.cell_center(c) for c in cells]
