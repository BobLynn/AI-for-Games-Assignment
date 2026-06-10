import math
from dataclasses import dataclass
from vec2 import Vec2
from agent import Agent
from obstacle import RectObstacle
from behaviors import arrive, avoid_rectangles, blend
from pathfinding import GridMap, search, cells_to_world
from decision import FSMDecision, UtilityDecision, Perception, PATROL, INVESTIGATE, CHASE, SEARCH, RETURN, ATTACK
from settings import *

@dataclass
class NoiseStimulus:
    """聲音刺激：位置、強度與存在時間，用來模擬腳步聲或丟物品的聲音。"""

    position: Vec2
    strength: float
    age: float = 0.0

class StealthDecisionSimulation:
    """整合玩家、守衛、感知、決策、路徑搜尋與 steering 的主要模擬類別。"""

    def __init__(self, decision_mode="fsm", adaptive=True, chase_weight=1.0,
                 investigate_weight=1.0, scripted=True):
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT
        self.scripted = scripted
        # 地圖障礙物會同時影響繪圖、路徑搜尋、視線遮擋與避障。
        self.obstacles = self._make_obstacles()
        self.grid = GridMap(self.width, self.height, self.obstacles)
        self.guard = Agent(Vec2(96, 96), radius=11, max_speed=MAX_SPEED)
        self.player = Agent(Vec2(780, 520), radius=10, max_speed=140)
        self.patrol_points = [Vec2(96, 96), Vec2(380, 96), Vec2(660, 120), Vec2(700, 470), Vec2(360, 510), Vec2(120, 420)]
        self.patrol_index = 1
        self.goal = self.patrol_points[self.patrol_index].copy()
        # current_path 是世界座標 waypoint；path_cells 則保留格子座標版本方便除錯/評估。
        self.current_path = []
        self.path_cells = []
        self.algorithm = "astar"
        self.heuristic = "euclidean"
        self.time = 0.0
        self.noises = []
        self.last_seen_position = None
        self.last_noise_position = None
        self.time_since_seen = 999.0
        self.last_state = None
        self.state_log = []
        self.replans = 0
        self.detections = 0
        self.investigations = 0
        self.caught = False
        self.first_detection_time = None
        self.mode_name = decision_mode
        if decision_mode == "utility":
            # Utility 模式可切換 adaptive alertness，也可調整追逐/調查行為權重做實驗。
            self.brain = UtilityDecision(adaptive=adaptive, chase_weight=chase_weight,
                                         investigate_weight=investigate_weight)
        else:
            self.brain = FSMDecision()
        self._plan_to(self.goal)

    def _make_obstacles(self):
        """建立固定地圖：外框牆加上中間走廊，讓 pathfinding 和視線遮擋有意義。"""
        return [
            RectObstacle(0, 0, SCREEN_WIDTH, 20), RectObstacle(0, SCREEN_HEIGHT-20, SCREEN_WIDTH, 20),
            RectObstacle(0, 0, 20, SCREEN_HEIGHT), RectObstacle(SCREEN_WIDTH-20, 0, 20, SCREEN_HEIGHT),
            RectObstacle(210, 70, 60, 260), RectObstacle(300, 260, 270, 55),
            RectObstacle(610, 70, 65, 260), RectObstacle(160, 430, 300, 55),
            RectObstacle(540, 420, 240, 55), RectObstacle(445, 120, 55, 115),
            RectObstacle(445, 350, 55, 150),
        ]

    def reset(self):
        """用目前模式重新建立模擬，但保留 Utility 的 adaptive/weight 設定。"""
        mode = self.mode_name
        adaptive = getattr(self.brain, "adaptive", True)
        chase = getattr(self.brain, "chase_weight", 1.0)
        inv = getattr(self.brain, "investigate_weight", 1.0)
        self.__init__(decision_mode=mode, adaptive=adaptive, chase_weight=chase, investigate_weight=inv, scripted=self.scripted)

    def _plan_to(self, target):
        """從守衛目前位置到目標位置規劃路徑，並把格子路徑轉成可行走 waypoint。"""
        start = self.grid.world_to_cell(self.guard.position)
        goal = self.grid.world_to_cell(target)
        cells, info = search(self.grid, start, goal, self.algorithm, self.heuristic)
        self.path_cells = cells
        self.current_path = cells_to_world(self.grid, cells)
        self.replans += 1
        return info

    def add_noise(self, position, strength=1.0):
        """新增一個聲音事件；守衛是否聽到會由距離、強度與 age 共同決定。"""
        self.noises.append(NoiseStimulus(position.copy(), strength))

    def _script_player(self, dt):
        # A deterministic route used by experiments and the demo.
        route = [
            (0, Vec2(780, 520)), (6, Vec2(700, 515)), (11, Vec2(620, 360)),
            (18, Vec2(540, 300)), (25, Vec2(510, 145)), (34, Vec2(650, 130)),
            (44, Vec2(760, 470)), (54, Vec2(790, 520)),
        ]
        target = route[-1][1]
        for t, p in route:
            if self.time >= t:
                target = p
        self.player.acceleration = arrive(self.player, target, max_speed=105, max_accel=240)
        self.player.update(dt)
        # Scripted noise events simulate thrown items or footsteps.
        for trigger_t, pos, strength in [(8.0, Vec2(370, 115), 1.0), (21.0, Vec2(520, 300), 0.7), (38.0, Vec2(690, 435), 1.0)]:
            if self.time < trigger_t <= self.time + dt:
                self.add_noise(pos, strength)

    def _manual_player(self, dt, keys):
        direction = Vec2()
        if keys.get("left", False): direction.x -= 1
        if keys.get("right", False): direction.x += 1
        if keys.get("up", False): direction.y -= 1
        if keys.get("down", False): direction.y += 1
        desired = direction.normalized() * self.player.max_speed
        self.player.acceleration = (desired - self.player.velocity).clamp_length(320)
        self.player.update(dt)

    def _can_see_player(self):
        to_player = self.player.position - self.guard.position
        dist = to_player.length()
        if dist > VISION_RANGE:
            return False, dist
        if dist < 200.0:
            # 近距離時簡化成一定看見，讓 demo 中追逐事件穩定發生。
            return True, dist
        forward = Vec2(math.cos(self.guard.orientation), math.sin(self.guard.orientation))
        if self.guard.velocity.length() < 4:
            # 守衛幾乎靜止時，用目前目標方向當作面向，避免視錐方向停在舊速度上。
            forward = (self.goal - self.guard.position).normalized()
        dot = forward.x * to_player.normalized().x + forward.y * to_player.normalized().y
        angle = math.degrees(math.acos(max(-1.0, min(1.0, dot)))) if dist > 1e-6 else 0
        if angle > VISION_ANGLE_DEG * 0.5:
            return False, dist
        # 角度與距離都通過後，最後用 line_of_sight 確認中間沒有牆擋住。
        return self.grid.line_of_sight(self.guard.position, self.player.position), dist

    def _best_noise(self):
        """從所有仍有效的聲音中挑出守衛目前聽得最清楚的一個。"""
        best = None
        best_score = 0.0
        for n in self.noises:
            if n.age > NOISE_LIFETIME:
                continue
            dist = self.guard.position.distance_to(n.position)
            if dist <= HEARING_RANGE * n.strength:
                # 分數會因距離與時間衰減；越近、越新、越大聲的事件越容易被採用。
                score = n.strength * max(0.0, 1.0 - dist / HEARING_RANGE) * max(0.0, 1.0 - n.age / NOISE_LIFETIME)
                if score > best_score:
                    best = n
                    best_score = score
        return best, best_score

    def _perceive(self):
        """把原始世界狀態整理成 Decision 需要的 Perception 物件。"""
        sees, dist = self._can_see_player()
        best_noise, noise_score = self._best_noise()
        if sees:
            self.last_seen_position = self.player.position.copy()
            self.time_since_seen = 0.0
            if self.first_detection_time is None:
                self.first_detection_time = self.time
            self.detections += 1
        # Decision 不直接碰 simulation 內部資料，透過 Perception 降低耦合。
        p = Perception(
            sees_player=sees,
            hears_noise=best_noise is not None,
            distance_to_player=dist,
            noise_position=best_noise.position.copy() if best_noise else None,
            noise_strength=noise_score,
            last_seen_position=self.last_seen_position.copy() if self.last_seen_position else None,
        )
        return p

    def _arrived(self, target, radius=WAYPOINT_RADIUS):
        return self.guard.position.distance_to(target) <= radius

    def _update_goal_from_state(self, state, perception):
        """依決策狀態更新守衛的移動目標，必要時重新規劃路徑。"""
        old_goal = self.goal.copy()
        if state == PATROL:
            if self._arrived(self.patrol_points[self.patrol_index], 22):
                # 巡邏到目前巡邏點後，切到下一個巡邏點形成循環路線。
                self.patrol_index = (self.patrol_index + 1) % len(self.patrol_points)
            self.goal = self.patrol_points[self.patrol_index].copy()
        elif state == INVESTIGATE and perception.noise_position is not None:
            self.goal = perception.noise_position.copy()
            self.last_noise_position = perception.noise_position.copy()
            self.investigations += 1
        elif state == CHASE:
            # 追逐時目標直接設為玩家目前位置，因此會頻繁 replanning。
            self.goal = self.player.position.copy()
        elif state == ATTACK:
            self.goal = self.guard.position.copy()
            self.guard.stop()
            if perception.distance_to_player <= ATTACK_RANGE:
                self.caught = True
        elif state == SEARCH:
            self.goal = (self.last_seen_position or self.last_noise_position or self.guard.position).copy()
        elif state == RETURN:
            self.goal = self.patrol_points[self.patrol_index].copy()

        if self.goal.distance_to(old_goal) > CELL_SIZE * 0.55 or not self.current_path:
            # 目標變動超過半格才重新規劃，可減少每幀重跑 A* 的成本。
            self._plan_to(self.goal)

    def _follow_path(self):
        if not self.current_path:
            self.guard.acceleration = arrive(self.guard, self.goal)
            return
        # Drop reached waypoints.
        while self.current_path and self.guard.position.distance_to(self.current_path[0]) < WAYPOINT_RADIUS:
            self.current_path.pop(0)
        target = self.current_path[0] if self.current_path else self.goal
        # 主要力讓守衛抵達下一個 waypoint，輔助力用來避免靠牆或卡進障礙物。
        path_force = arrive(self.guard, target)
        avoid_force = avoid_rectangles(self.guard, self.obstacles)
        self.guard.acceleration = blend((path_force, 1.0), (avoid_force, 0.65))

    def step(self, dt, manual_keys=None):
        """推進一幀模擬：更新刺激、玩家、感知、決策、守衛目標與物理位置。"""
        self.time += dt
        self.time_since_seen += dt
        for n in self.noises:
            n.age += dt
        self.noises = [n for n in self.noises if n.age <= NOISE_LIFETIME]

        if self.scripted or manual_keys is None:
            self._script_player(dt)
        else:
            self._manual_player(dt, manual_keys)

        perception = self._perceive()
        context = {
            # context 是 Perception 以外的「任務狀態」，例如是否到達目標或多久沒看到玩家。
            "arrived_at_goal": self._arrived(self.goal, 22),
            "returned_to_patrol": self._arrived(self.patrol_points[self.patrol_index], 28),
            "time_since_seen": self.time_since_seen,
            "has_last_seen": self.last_seen_position is not None,
        }
        state = self.brain.update(dt, perception, context)
        if state != self.last_state:
            # 記錄狀態變化時間，方便之後分析 FSM/Utility 的切換頻率。
            self.state_log.append((self.time, state))
            self.last_state = state
        self._update_goal_from_state(state, perception)
        if state != ATTACK:
            self._follow_path()
        self.guard.update(dt)
        return state, perception

    def metrics(self):
        """回傳實驗指標，evaluate_decision.py 會把這些資料寫成 CSV。"""
        avg_alert = getattr(self.brain, "alertness", 0.0)
        return {
            "mode": self.mode_name,
            "time": round(self.time, 2),
            "caught": int(self.caught),
            "first_detection_time": round(self.first_detection_time, 2) if self.first_detection_time is not None else -1,
            "detections": self.detections,
            "investigations": self.investigations,
            "state_switches": self.brain.switch_count,
            "replans": self.replans,
            "alertness": round(avg_alert, 3),
            "final_state": self.brain.state,
        }
