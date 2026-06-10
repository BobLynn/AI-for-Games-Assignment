import heapq
import math
from vec2 import Vec2
from settings import CELL_SIZE

class GridMap:
    """把連續的像素世界轉成格子地圖，供 Dijkstra/A* 搜尋路徑。"""

    def __init__(self, width, height, obstacles, cell_size=CELL_SIZE):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.cols = width // cell_size
        self.rows = height // cell_size
        self.obstacles = obstacles

    def in_bounds(self, node):
        """node 是 (col, row)，檢查它是否仍在地圖格線範圍內。"""
        x, y = node
        return 0 <= x < self.cols and 0 <= y < self.rows

    def cell_center(self, node):
        """把格子座標轉回世界座標，取格子的中心點作為路徑 waypoint。"""
        x, y = node
        return Vec2((x + 0.5) * self.cell_size, (y + 0.5) * self.cell_size)

    def world_to_cell(self, p):
        """把像素位置轉成格子座標，並 clamp 在地圖內避免索引超界。"""
        x = max(0, min(self.cols - 1, int(p.x // self.cell_size)))
        y = max(0, min(self.rows - 1, int(p.y // self.cell_size)))
        return (x, y)

    def blocked(self, node):
        """判斷格子是否被牆壁佔用；障礙物會膨脹一點，替角色半徑留安全距離。"""
        p = self.cell_center(node)
        if p.x < 0 or p.y < 0 or p.x >= self.width or p.y >= self.height:
            return True
        return any(obs.inflate_contains(p, 8.0) for obs in self.obstacles)

    def neighbors(self, node):
        """產生八方向鄰居；直走成本 1，斜走成本 sqrt(2)。"""
        x, y = node
        dirs = [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
        for dx, dy in dirs:
            nxt = (x + dx, y + dy)
            if not self.in_bounds(nxt) or self.blocked(nxt):
                continue
            if abs(dx) + abs(dy) == 2:
                # 禁止「切牆角」：斜走時兩個正交方向都不能被牆擋住。
                if self.blocked((x + dx, y)) or self.blocked((x, y + dy)):
                    continue
                cost = math.sqrt(2)
            else:
                cost = 1.0
            yield nxt, cost

    def line_of_sight(self, a, b, step=8.0):
        """沿著 a 到 b 的線段取樣，若任一點碰到障礙物就代表視線被擋住。"""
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
    """A* 用的啟發式距離；weighted 會更積極靠近目標但可能犧牲最短路保證。"""
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    if mode == "manhattan":
        return dx + dy
    if mode == "weighted":
        return 1.25 * math.hypot(dx, dy)
    return math.hypot(dx, dy)


def reconstruct(came_from, current):
    """從終點一路沿 came_from 回推到起點，再反轉成正向路徑。"""
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def search(grid, start, goal, algorithm="astar", heuristic_mode="euclidean"):
    """通用搜尋函式；algorithm='astar' 時是 A*，否則 priority 只看 g_cost 近似 Dijkstra。"""
    if grid.blocked(start) or grid.blocked(goal):
        return [], {"expanded": 0, "cost": math.inf}
    open_heap = []
    # open_heap 是 frontier，heapq 會讓 priority 最小的節點優先被展開。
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
                # 找到更便宜的走法時，更新 parent 與目前已知最低成本。
                g_cost[nxt] = new_cost
                came_from[nxt] = current
                priority = new_cost
                if algorithm == "astar":
                    # A* priority = 已花費成本 g + 預估剩餘成本 h。
                    priority += heuristic(nxt, goal, heuristic_mode)
                heapq.heappush(open_heap, (priority, nxt))
    return [], {"expanded": expanded, "cost": math.inf}


def cells_to_world(grid, cells):
    """把搜尋得到的格子路徑轉成可供 agent 跟隨的世界座標路徑。"""
    return [grid.cell_center(c) for c in cells]
